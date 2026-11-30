# Edit and Delete Insights Implementation Plan

> **Update:** after this plan was carried out, editing changed from `prompt()` boxes to a form inside the card. The spec describes the current design; the edit steps in Task 2 are out of date.

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Let users edit and delete their own insights from the feed and profile pages.

**Architecture:** Two POST routes in `app.py` share one ownership check. A shared card template shows the controls to the author, and a small script fills hidden forms using `prompt()` and `confirm()`, as bio editing does.

**Tech Stack:** Flask 2.2.3, Flask-SQLAlchemy 2.5.1, Jinja, Bootstrap 5, plain JavaScript.

**Spec:** `docs/superpowers/specs/2026-11-29-edit-delete-insights-design.md`

## Global Constraints

- Follow existing conventions and add as little code as possible. No new dependencies.
- No database changes and no "edited" label. An edit leaves `date` unchanged.
- Verification must not change the real `app.db`.
- The repo has no tests, so the test script lives outside it at `$TEST` (below) and is not committed.
- Don't commit or push until asked. When asked, commit directly to `main`.

`TEST=/private/tmp/claude-501/-Users-brig-dev-no-end-insight/dbe7e4b6-cd4f-4692-91e2-8b55a6e4f196/scratchpad/test_insights.py`

Run it from the repo root with `PYTHONPATH=. .venv/bin/python $TEST -v`.

## Review Focus

- A title or body with quotes, `<script>` or line breaks must reach the prompt as text, without breaking the page (Task 2 test).
- Deleting or editing an insight that is already gone, such as from an old tab, returns 404 (Task 1 test).
- A signed-in user who sends a request for someone else's insight directly gets 403, and nothing changes (Task 1 test).
- A GET to either route returns 405, so a link cannot change data (Task 1 test).
- A request with no referrer lands on the feed (Task 1 test).

---

### Task 1: Server routes and cookie setting

**Files:**
- Modify: `app.py`
- Test: `$TEST`

**Interfaces:**
- Consumes: `get_auth_user_from_session()`, `Insight`
- Produces:
  - `get_own_insight_or_abort(insight_id: int) -> Insight`, under `# Utils`. Aborts 401 if signed out, then 404 if missing (`Insight.query.get_or_404`), then 403 if `author_id` isn't the signed-in user's.
  - `api_update_insight(insight_id)` at `POST /api/update-insight/<int:insight_id>`, with form fields `insight-title` and `insight-body`
  - `api_delete_insight(insight_id)` at `POST /api/delete-insight/<int:insight_id>`

- [ ] **Step 1: Write the failing tests**

```python
import unittest, os, tempfile
from app import app, db, User, Insight

path = os.path.join(tempfile.mkdtemp(), "test.db")
app.config.update(SQLALCHEMY_DATABASE_URI="sqlite:///" + path, SECRET_KEY="test", TESTING=True)


class Base(unittest.TestCase):
    def setUp(self):
        self.ctx = app.app_context()
        self.ctx.push()
        assert db.engine.url.database == path  # never the real app.db
        db.drop_all()
        db.create_all()
        db.session.add_all([User(id=1, username="me", password="pass1"),
                            User(id=2, username="them", password="pass2")])
        db.session.add_all([Insight(id=1, title="Mine", body="My body", author_id=1),
                            Insight(id=2, title="Theirs", body="Their body", author_id=2)])
        db.session.commit()
        self.client = app.test_client()

    def tearDown(self):
        db.session.remove()
        self.ctx.pop()

    def login(self):
        with self.client.session_transaction() as s:
            s["user_id"] = 1

    def get(self, insight_id):
        db.session.expire_all()
        return Insight.query.get(insight_id)

    def update(self, insight_id, title="New", body="New body", **kw):
        return self.client.post(f"/api/update-insight/{insight_id}",
                                data={"insight-title": title, "insight-body": body}, **kw)

    def delete(self, insight_id, **kw):
        return self.client.post(f"/api/delete-insight/{insight_id}", **kw)


class RouteTests(Base):
    def test_signed_out_is_401(self):
        self.assertEqual(self.update(1).status_code, 401)
        self.assertEqual(self.delete(1).status_code, 401)
        self.assertEqual(self.get(1).title, "Mine")

    def test_missing_is_404(self):
        self.login()
        self.assertEqual(self.update(99).status_code, 404)
        self.delete(1)
        self.assertEqual(self.delete(1).status_code, 404)

    def test_not_owner_is_403(self):
        self.login()
        self.assertEqual(self.update(2).status_code, 403)
        self.assertEqual(self.delete(2).status_code, 403)
        self.assertEqual(self.get(2).title, "Theirs")

    def test_get_is_405(self):
        self.login()
        for url in ("/api/update-insight/1", "/api/delete-insight/1"):
            self.assertEqual(self.client.get(url).status_code, 405)

    def test_update_keeps_date_and_returns_to_referrer(self):
        self.login()
        date = self.get(1).date
        res = self.update(1, headers={"Referer": "http://localhost/profile"})
        self.assertEqual(res.location, "http://localhost/profile")
        i = self.get(1)
        self.assertEqual((i.title, i.body, i.date), ("New", "New body", date))

    def test_empty_value_saves_nothing(self):
        self.login()
        for title, body in (("", "x"), ("x", "")):
            self.update(1, title, body)
            self.assertEqual((self.get(1).title, self.get(1).body), ("Mine", "My body"))
        with self.client.session_transaction() as s:
            self.assertEqual(s["_flashes"][-1][0], "error")

    def test_delete_without_referrer_goes_to_feed(self):
        self.login()
        self.assertEqual(self.delete(1).location, "/")
        self.assertIsNone(self.get(1))
        with self.client.session_transaction() as s:
            self.assertEqual(s["_flashes"][-1][0], "success")

    def test_cookie_is_samesite_lax(self):
        res = self.client.post("/api/login", data={"username": "me", "password": "pass1"})
        self.assertIn("SameSite=Lax", res.headers["Set-Cookie"])


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: Run the tests and confirm they fail**

Expected: FAIL. The new routes return 404 and the cookie has no `SameSite`.

- [ ] **Step 3: Implement the interfaces above in `app.py`**

- Set `app.config["SESSION_COOKIE_SAMESITE"] = "Lax"` next to the other config.
- Put the routes after `api_update_bio`. Both redirect to `request.referrer or url_for("index")`.
- Validate like `api_post`: save only if title and body are both non-empty.
- Flash messages: `'Insight updated successfully'` (`success`), `'Invalid insight data'` (`error`), `'Insight deleted successfully'` (`success`).

- [ ] **Step 4: Run the tests and confirm they pass**

Expected: 8 tests, OK.

### Task 2: Shared card and browser controls

**Files:**
- Create: `templates/insight_card.html`, `static/js/insight.js`
- Modify: `templates/feed.html`, `templates/profile.html`
- Test: `$TEST`

**Interfaces:**
- Consumes: `api_update_insight` and `api_delete_insight` from Task 1; template variables `insight` and `auth_user`
- Produces:
  - `insight_card.html`: the current card markup, included inside each page's loop. When `insight.author_id == auth_user.id`, it also shows pencil (`bi-pencil`) and trash (`bi-trash`) icon links to the right of the title, using the `icon-link` class, each with `title` and `aria-label` of `Edit` or `Delete`.
  - Each link sits in its own POST form. Use classes, not ids, since a page has many cards. The edit form has class `edit-insight-form`, `data-title`, `data-body`, and hidden inputs `insight-title` and `insight-body`. The delete form has class `delete-insight-form`.

- [ ] **Step 1: Add the failing tests above the `__main__` block**

```python
class PageTests(Base):
    def test_controls_only_on_own_insights(self):
        self.login()
        for url, own in (("/", True), ("/profile", True), ("/profile/them", False)):
            html = self.client.get(url).get_data(as_text=True)
            self.assertEqual(html.count("/api/update-insight/1"), int(own), url)
            self.assertEqual(html.count("/api/delete-insight/1"), int(own), url)
            self.assertNotIn("/api/update-insight/2", html)
            self.assertNotIn("/api/delete-insight/2", html)
            self.assertEqual("js/insight.js" in html, True, url)

    def test_special_characters_are_escaped(self):
        self.login()
        self.update(1, 'Say "hi"', "<script>x</script>\nline two")
        html = self.client.get("/").get_data(as_text=True)
        self.assertIn('data-title="Say &#34;hi&#34;"', html)
        self.assertIn('data-body="&lt;script&gt;x&lt;/script&gt;\nline two"', html)
        self.assertNotIn("<script>x</script>", html)
```

- [ ] **Step 2: Run the tests and confirm the new ones fail**

Expected: 2 failures in `PageTests`; `RouteTests` pass.

- [ ] **Step 3: Create the card template and include it in both pages**

Replace each page's card markup with `{% include "insight_card.html" %}`. Load `js/insight.js` in each page's `scripts` block; `feed.html` needs a new block, and `profile.html` keeps `profile.js`.

- [ ] **Step 4: Write `static/js/insight.js`, in the style of `profile.js`**

- Edit: `prompt("Edit title", form.dataset.title)`, then `prompt("Edit body", form.dataset.body)`. If either returns `null` (Cancel), stop without submitting. Otherwise, fill the hidden inputs and submit. Submit empty strings too, so the server shows the error toast.
- Delete: submit only if `confirm("Delete this insight? This can't be undone.")` returns true.

- [ ] **Step 5: Run the tests and confirm they pass**

Expected: 10 tests, OK.

- [ ] **Step 6: Check in a browser**

The tests don't run JavaScript. Run the app against the temporary database, never `app.db`. On both the feed and your profile, check that the prompts are prefilled, that cancelling either one changes nothing, that emptying a field shows the error toast, and that saving works. Check both cancel and confirm for Delete. If no browser tool is available, say this step wasn't run.

- [ ] **Step 7: Confirm the diff**

Run: `git status --short`
Expected: only the files listed in these tasks, plus `docs/`.
