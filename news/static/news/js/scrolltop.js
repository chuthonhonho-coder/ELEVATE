document.addEventListener("DOMContentLoaded", function() {
    const topBtn = document.querySelector('.dmtop');
    if (!topBtn) return;

    // Ẩn mặc định
    topBtn.classList.add('hidden');

    // Hiện/ẩn khi scroll
    window.addEventListener('scroll', () => {
        if (window.scrollY > 300) {
            topBtn.classList.remove('hidden');
        } else {
            topBtn.classList.add('hidden');
        }
    });

    // Scroll mượt lên đầu trang khi click
    topBtn.addEventListener('click', e => {
        e.preventDefault();
        window.scrollTo({ top: 0, behavior: 'smooth' });
    });
});
