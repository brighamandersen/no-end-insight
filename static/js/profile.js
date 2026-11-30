document
  .getElementById("edit-bio-button")
  ?.addEventListener("click", function () {
    const newBio = prompt("Change your bio here");

    if (newBio) {
      // Populate the hidden input field with the bio value
      document.getElementById("bio-input").value = newBio;
      document.getElementById("bio-form").submit();
    }
  });
