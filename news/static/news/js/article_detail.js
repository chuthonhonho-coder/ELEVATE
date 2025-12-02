document.addEventListener("DOMContentLoaded", function () {
    const commentsDiv = document.getElementById("comments");
    const submitBtn = document.getElementById("submit-comment");
    const textarea = document.getElementById("comment-content");

    // Lấy CSRF từ cookie
    function getCSRF() {
        const name = "csrftoken";
        const value = document.cookie.split("; ").find(row => row.startsWith(name + "="));
        return value ? decodeURIComponent(value.split("=")[1]) : "";
    }

    // Escape HTML tránh XSS
    function escapeHtml(unsafe) {
        if (!unsafe) return "";
        return String(unsafe)
            .replace(/&/g, "&amp;")
            .replace(/</g, "&lt;")
            .replace(/>/g, "&gt;")
            .replace(/"/g, "&quot;")
            .replace(/'/g, "&#039;");
    }

    // Tạo node comment mới
    function createCommentNode(data) {
        const wrapper = document.createElement("div");
        wrapper.className = "comment-wrapper";
        wrapper.innerHTML = `
            <div class="comment-text row" data-id="${data.id}">
                <div class="col-lg-1 col-md-1 col-sm-2 col-xs-2">
                    <div class="profile">
                        <div class="avatar-circle">${String(data.user).charAt(0).toUpperCase()}</div>
                    </div>
                </div>
                <div class="col-lg-11 col-md-11 col-sm-10 col-xs-10">
                    <div class="comment-content">
                        <h5><strong>${escapeHtml(data.user)}</strong></h5>
                        <p class="msg">${escapeHtml(data.content)}</p>
                        <div class="comment-meta">
                            <span class="like-btn action-item" data-id="${data.id}">
                                <i class="fa fa-thumbs-up"></i> Thích
                                <strong id="like-count-${data.id}">${data.likes_count ?? 0}</strong>
                            </span>
                            <span class="reply-toggle action-item" data-id="${data.id}">
                                <i class="fa fa-reply"></i> Trả lời
                                <strong id="reply-count-${data.id}">${data.replies_count ?? 0}</strong>
                            </span>
                            <span class="report-btn action-item" data-id="${data.id}">
                                <i class="fa fa-flag"></i> Báo cáo
                            </span>
                        </div>
                    </div>

                    <div class="reply-form" style="display: none;">
                        <textarea class="reply-content" placeholder="Viết phản hồi..." rows="2"></textarea>
                        <button type="button" class="reply-submit-btn" data-id="${data.id}">Gửi</button>
                    </div>

                    <div class="replies-wrapper" style="display: none;" data-id="${data.id}"></div>
                </div>
            </div>
            <div class="comment-separator"></div>
        `;
        return wrapper;
    }

    // --------- Gửi comment mới ---------
    if (submitBtn) {
        submitBtn.addEventListener("click", async function (e) {
            e.preventDefault();
            const content = textarea.value.trim();
            if (!content) return alert("Vui lòng nhập bình luận!");

            try {
                const res = await fetch(`/comment/add/{{ article.id }}/`, {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/x-www-form-urlencoded",
                        "X-CSRFToken": getCSRF()
                    },
                    body: "content=" + encodeURIComponent(content)
                });
                const data = await res.json();
                if (data.error) return alert("Lỗi: " + data.error);

                const node = createCommentNode({
                    id: data.id,
                    user: data.user,
                    content: data.content,
                    likes_count: 0,
                    replies_count: 0
                });

                commentsDiv.insertBefore(node, commentsDiv.firstChild);
                textarea.value = "";
            } catch (err) {
                console.error(err);
                alert("Có lỗi khi gửi bình luận.");
            }
        });
    }

    // --------- Event delegation cho comments ---------
    commentsDiv.addEventListener("click", function (e) {
        const target = e.target;

        // Reply submit
        const replyBtn = e.target.closest(".reply-submit-btn");
if (replyBtn) {
    e.stopPropagation();   // chặn lan event
    e.preventDefault();    // chặn submit form (nếu là button type=submit)
    handleReplySubmit(replyBtn);
    return;
}

        const action = target.closest(".action-item");
        if (!action) return;

        const commentItem = action.closest(".comment-text");
        if (!commentItem) return;
        const commentId = action.dataset.id;

        // Reply toggle
        if (action.classList.contains("reply-toggle")) {
            const replyForm = commentItem.querySelector(".reply-form");
            const repliesWrapper = commentItem.querySelector(".replies-wrapper");
            if (!replyForm || !repliesWrapper) return;

            const hidden = getComputedStyle(replyForm).display === "none";
            replyForm.style.display = hidden ? "block" : "none";
            repliesWrapper.style.display = hidden ? "block" : "none";
            return;
        }

        // Like
        if (action.classList.contains("like-btn")) {
            e.preventDefault();
            fetch(`/comment/like/${commentId}/`, {
                method: "POST",
                headers: { "X-CSRFToken": getCSRF() }
            })
                .then(res => res.json())
                .then(data => {
                    const likeCountEl = commentItem.querySelector(`#like-count-${commentId}`);
                    if (likeCountEl) likeCountEl.innerText = data.likes_count;
                })
                .catch(err => console.error(err));
            return;
        }

        // Report
        if (action.classList.contains("report-btn")) {
            e.preventDefault();
            const reason = prompt("Nhập lý do báo cáo (tùy chọn):");
            fetch(`/comment/report/${commentId}/`, {
                method: "POST",
                headers: {
                    "Content-Type": "application/x-www-form-urlencoded",
                    "X-CSRFToken": getCSRF()
                },
                body: "reason=" + encodeURIComponent(reason || "")
            })
                .then(res => res.json())
                .then(data => alert(data.message))
                .catch(err => console.error(err));
            return;
        }
    });

    // --------- Gửi reply ---------
    async function handleReplySubmit(button) {
        const commentItem = button.closest(".comment-text");
        if (!commentItem) return;

        const commentId = button.dataset.id;
        const contentBox = commentItem.querySelector(".reply-content");
        if (!contentBox) return;

        const content = contentBox.value.trim();
        if (!content) return alert("Vui lòng nhập nội dung phản hồi!");

        try {
            const res = await fetch(`/comment/reply/${commentId}/`, {
                method: "POST",
                headers: {
                    "Content-Type": "application/x-www-form-urlencoded",
                    "X-CSRFToken": getCSRF()
                },
                body: "content=" + encodeURIComponent(content)
            });
            const data = await res.json();
            if (data.error) return alert("Lỗi: " + data.error);

            const repliesWrapper = commentItem.querySelector(`.replies-wrapper[data-id="${commentId}"]`);
            repliesWrapper.style.display = "block";

            // tránh duplicate
            if (!repliesWrapper.querySelector(`[data-reply-id="${data.id}"]`)) {
                const replyHtml = `
                <div class="reply-item row" data-reply-id="${data.id}">
                    <div class="col-lg-1 col-md-1 col-sm-2 col-xs-2">
                        <div class="profile">
                            <div class="avatar-circle small">${data.user.charAt(0).toUpperCase()}</div>
                        </div>
                    </div>
                    <div class="col-lg-11 col-md-11 col-sm-10 col-xs-10">
                        <div class="comment-content">
                            <h5><strong>${escapeHtml(data.user)}</strong></h5>
                            <p class="msg">${escapeHtml(data.content)}</p>
                            <div class="comment-meta">
                                <span class="comment-time">vừa xong</span>
                            </div>
                        </div>
                    </div>
                </div>`;
                repliesWrapper.insertAdjacentHTML("afterbegin", replyHtml);

                // Cập nhật reply-count
                const replyCountEl = commentItem.querySelector(`#reply-count-${commentId}`);
                if (replyCountEl) replyCountEl.innerText = parseInt(replyCountEl.innerText || "0") + 1;
            }

            contentBox.value = "";

        } catch (err) {
            console.error(err);
            alert("Có lỗi khi gửi phản hồi.");
        }
    }
});

// STICKY SIDEBAR
const sidebar = document.querySelector('.sidebar-sticky');
const content = document.querySelector('.col-md-9');
const sidebarParent = sidebar.parentElement;

const sidebarOriginalWidth = sidebar.offsetWidth; // lưu lại width ban đầu

window.addEventListener('scroll', () => {
    const offsetTop = 20;
    const sidebarHeight = sidebar.offsetHeight;

    if (window.scrollY + offsetTop > sidebarParent.offsetTop &&
        window.scrollY + sidebarHeight + offsetTop < content.offsetTop + content.offsetHeight) {
        sidebar.style.position = 'fixed';
        sidebar.style.top = offsetTop + 'px';
        sidebar.style.width = sidebarOriginalWidth + 'px'; // giữ width
    } else if (window.scrollY + sidebarHeight + offsetTop >= content.offsetTop + content.offsetHeight) {
        sidebar.style.position = 'absolute';
        sidebar.style.top = (content.offsetHeight - sidebarHeight) + 'px';
        sidebar.style.width = sidebarOriginalWidth + 'px'; // giữ width
    } else {
        sidebar.style.position = 'static';
        sidebar.style.top = 'auto';
        sidebar.style.width = 'auto'; // trả về width mặc định
    }
});