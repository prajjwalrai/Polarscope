/**
 * Polar Science Portal — Main Frontend Script
 * Handles global UI interactions, theme persistence, and icon initialization.
 */
document.addEventListener('DOMContentLoaded', function () {
  // Initialize Lucide icons
  if (typeof lucide !== 'undefined') {
    lucide.createIcons();
  }

  // Toast / flash message dismissal auto-fade
  const flashMessages = document.querySelectorAll('.flash');
  flashMessages.forEach(function (msg) {
    setTimeout(function () {
      msg.style.transition = 'opacity 0.4s ease';
      msg.style.opacity = '0';
      setTimeout(function () {
        if (msg.parentElement) msg.remove();
      }, 400);
    }, 5000);
  });
});
