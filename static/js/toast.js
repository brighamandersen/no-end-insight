// Show any flashed messages as toasts (they auto-hide after 3 seconds)
document.querySelectorAll(".toast").forEach(function (toastEl) {
  new bootstrap.Toast(toastEl, { delay: 3000 }).show();
});
