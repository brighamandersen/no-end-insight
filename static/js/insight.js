// Swap a card between viewing and editing
document.querySelectorAll(".insight-card").forEach(function (card) {
  const view = card.querySelector(".insight-view");
  const form = card.querySelector(".edit-insight-form");

  function setEditing(isEditing) {
    view.hidden = isEditing;
    form.hidden = !isEditing;
  }

  card
    .querySelector(".edit-insight-link")
    ?.addEventListener("click", function (event) {
      event.preventDefault(); // Prevent the default link behavior
      setEditing(true);
    });

  card
    .querySelector(".cancel-edit-button")
    ?.addEventListener("click", function () {
      form.reset(); // Puts the original values back
      setEditing(false);
    });
});

document.querySelectorAll(".delete-insight-link").forEach(function (link) {
  link.addEventListener("click", function (event) {
    event.preventDefault(); // Prevent the default link behavior

    if (confirm("Delete this insight? This can't be undone.")) {
      link.closest("form").submit();
    }
  });
});
