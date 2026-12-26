document.addEventListener("DOMContentLoaded", function () {
  const sidebar = document.getElementById("sidebar");
  const overlay = document.getElementById("sidebarOverlay");
  const menuBtn = document.querySelector(".mobile-menu-btn");
  const closeBtn = document.querySelector(".sidebar-close");

  if (!sidebar || !menuBtn) {
    return;
  }

  function toggleSidebar() {
    sidebar.classList.toggle("active");
    if (overlay) {
      overlay.classList.toggle("active");
    }
  }

  menuBtn.addEventListener("click", toggleSidebar);
  if (closeBtn) {
    closeBtn.addEventListener("click", toggleSidebar);
  }
  if (overlay) {
    overlay.addEventListener("click", toggleSidebar);
  }
});
