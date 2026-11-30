// Show any flashed messages as toasts (they auto-hide after a few seconds)
document.querySelectorAll(".toast").forEach(function (toastEl) {
  new bootstrap.Toast(toastEl).show();
});
