document.addEventListener("DOMContentLoaded", function () {
    const rows = document.querySelectorAll("tbody tr");
    const rowsPerPage = 7;
    let currentPage = 1;

    const totalPages = Math.ceil(rows.length / rowsPerPage);
    const pagination = document.getElementById("pagination");
    const prevBtn = document.getElementById("prev-page"); // nút <
    const nextBtn = document.getElementById("next-page"); // nút >

    // Tạo sẵn các nút số
    const pageNumbers = [];
    for (let i = 1; i <= totalPages; i++) {
        const li = document.createElement("li");
        const a = document.createElement("a");
        a.href = "#";
        a.innerText = i;
        a.classList.add("page-number");

        a.addEventListener("click", function (e) {
            e.preventDefault();
            currentPage = i;
            update();
        });

        li.appendChild(a);
        pagination.insertBefore(li, nextBtn.parentElement);
        pageNumbers.push(a);
    }

    function displayRows() {
        rows.forEach((row, index) => {
            row.style.display =
                index >= (currentPage - 1) * rowsPerPage &&
                index < currentPage * rowsPerPage
                    ? ""
                    : "none";
        });
    }

    function updatePaginationButtons() {
        pageNumbers.forEach(a => a.classList.remove("active"));
        pageNumbers[currentPage - 1].classList.add("active");

        // Disable prev/next khi đang ở đầu/cuối
        prevBtn.classList.toggle("disabled", currentPage === 1);
        nextBtn.classList.toggle("disabled", currentPage === totalPages);
    }

    // < → về trang đầu
    prevBtn.addEventListener("click", function () {
        if (currentPage !== 1) {
            currentPage = 1;
            update();
        }
    });

    // > → về trang cuối
    nextBtn.addEventListener("click", function () {
        if (currentPage !== totalPages) {
            currentPage = totalPages;
            update();
        }
    });

    function update() {
        displayRows();
        updatePaginationButtons();
    }

    update(); // Init
});
