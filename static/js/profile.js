// ----- Bio -----

// Swap the bio between viewing and editing
const bioView = document.getElementById("bio-view");
const bioForm = document.getElementById("bio-form");

function setEditingBio(isEditing) {
  bioView.hidden = isEditing;
  bioForm.hidden = !isEditing;
}

document
  .getElementById("edit-bio-button")
  ?.addEventListener("click", function () {
    setEditingBio(true);
  });

document
  .getElementById("cancel-bio-button")
  ?.addEventListener("click", function () {
    bioForm.reset(); // Puts the original value back
    setEditingBio(false);
  });

document
  .getElementById("clear-bio-button")
  ?.addEventListener("click", function () {
    if (confirm("Clear your bio? This can't be undone.")) {
      this.closest("form").submit();
    }
  });

// ----- Insight cards -----

// Swap a card between viewing and editing
document.querySelectorAll(".insight-card").forEach(function (card) {
  const view = card.querySelector(".insight-view");
  const form = card.querySelector(".edit-insight-form");

  function setEditing(isEditing) {
    view.hidden = isEditing;
    form.hidden = !isEditing;
  }

  card
    .querySelector(".edit-insight-button")
    ?.addEventListener("click", function () {
      setEditing(true);
    });

  card
    .querySelector(".cancel-edit-button")
    ?.addEventListener("click", function () {
      form.reset(); // Puts the original values back
      setEditing(false);
    });
});

document.querySelectorAll(".delete-insight-button").forEach(function (button) {
  button.addEventListener("click", function () {
    if (confirm("Delete this insight? This can't be undone.")) {
      button.closest("form").submit();
    }
  });
});
