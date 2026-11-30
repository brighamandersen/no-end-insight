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
