document
  .getElementById("edit-bio-link")
  ?.addEventListener("click", function (event) {
    event.preventDefault(); // Prevent the default link behavior

    const newBio = prompt("Change your bio here");

    if (newBio) {
      // Populate the hidden input field with the bio value
      document.getElementById("bio-input").value = newBio;
      document.getElementById("bio-form").submit();
    }
  });
