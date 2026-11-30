# Edit and delete your own insights

## Intent

Users can create and read insights. They should also be able to edit and delete
their own. This is an MVP: follow existing patterns and add as little code as
possible.

## Goals and non-goals

- Edit and Delete appear on every insight you wrote, on both the feed and
  profile pages.
- Ownership is checked in both the UI and the server.
- Not included: an "edited" label, database changes, a redesign of toasts or
  prompts, or full CSRF protection.

## Approaches

- **Prefilled `prompt()` boxes.** Built first. Two prompts in a row felt clunky,
  and the body had to be edited on one line.
- **Bootstrap modal.** One form on the same page, but needs pop-up markup and
  code to fill it in.
- **Edit inside the card (chosen).** Each of your cards holds a hidden form that
  replaces the card's contents while editing.
- **Reuse the New Post page.** Leaves the current page.

Editing inside the card replaced the prompts after trying them.

## Design

- **Card:** move the insight card into one template shared by the feed and
  profile pages. It shows Edit and Delete only when you are the author.
  The controls are pencil and trash icons with "Edit insight" and "Delete insight" tooltips and
  accessible labels.
- **Edit:** the pencil swaps the card's contents for a title field, a body text
  box, Save and Cancel. Cancel restores the original values. Both fields are
  required. Line breaks are kept when saving. The date stays the same.
- **Delete:** ask for confirmation with `confirm()`, then delete permanently.
- **Server:** add POST-only routes for edit and delete. Respond with 401 if
  signed out, 404 if the insight doesn't exist, and 403 if it isn't yours.
- **Afterward:** return to the page you came from (the feed if unknown) and show
  a success toast. An empty value shows an error toast.
- **Cookie:** set `SESSION_COOKIE_SAMESITE = "Lax"`.

## Left to the builder

Route names, markup and script structure, toast wording, and how to verify the
change. The project has no tests. Verification must not change the real
`app.db`.
