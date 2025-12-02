/* LỖI DO CD MÀ CD Ở ĐÂU RA VẬY?*/
document.addEventListener('DOMContentLoaded', () => {
  const btn = document.getElementById('chatbot-button');
  const win = document.getElementById('chatbot-window');
  const close = document.getElementById('chatbot-close');
  const send = document.getElementById('chatbot-send');
  const input = document.getElementById('chatbot-input');
  const messages = document.getElementById('chatbot-messages');

  // --- Dữ liệu về bóng rổ ---
  const data = [
    {
      q: ['luật chơi', 'cách chơi', 'basketball rules', 'quy tắc bóng rổ'],
      a: [
        'Một trận bóng rổ có 2 đội, mỗi đội gồm 5 cầu thủ thi đấu trên sân.',
        'Mục tiêu là đưa bóng vào rổ của đối phương càng nhiều càng tốt.',
        'Người chơi không được chạy khi cầm bóng – phải dẫn bóng (dribble) khi di chuyển.'
      ]
    },
    {
      q: ['thời gian thi đấu', 'mỗi hiệp bao lâu', 'trận bóng rổ dài bao nhiêu phút'],
      a: [
        'Giải NBA: 4 hiệp, mỗi hiệp 12 phút. ⏱️',
        'Giải FIBA (quốc tế): 4 hiệp, mỗi hiệp 10 phút.',
        'Nếu hòa, hai đội sẽ thi đấu hiệp phụ 5 phút để phân thắng bại.'
      ]
    },
    {
      q: ['vị trí trong bóng rổ', 'các vai trò', 'trung phong là gì', 'PG SG SF PF C'],
      a: [
        'Có 5 vị trí chính: PG (hậu vệ kiến thiết), SG (hậu vệ ghi điểm), SF (tiền phong phụ), PF (tiền phong chính), C (trung phong).',
        'PG điều phối lối chơi, còn C kiểm soát khu vực dưới rổ.',
        'Sự phối hợp giữa 5 vị trí là chìa khóa của chiến thuật bóng rổ hiện đại.'
      ]
    },
    {
      q: ['ghi điểm', 'tính điểm', '3 điểm', 'ném phạt'],
      a: [
        'Ném trong vạch 3 điểm: 2 điểm; ngoài vạch 3 điểm: 3 điểm; ném phạt: 1 điểm.',
        'Các pha phạm lỗi dẫn đến ném phạt – mỗi quả ném phạt thành công được 1 điểm.',
        'Những tay ném 3 điểm giỏi như Curry có thể xoay chuyển cục diện trận đấu.'
      ]
    },
    {
      q: ['ai là cầu thủ xuất sắc', 'ngôi sao NBA', 'cầu thủ nổi tiếng'],
      a: [
        'LeBron James, Stephen Curry, và Giannis Antetokounmpo là những ngôi sao hàng đầu hiện nay. 🌟',
        'Michael Jordan – huyền thoại vĩ đại nhất mọi thời đại. 🐐',
        'Ngoài ra còn có Kobe Bryant, Kevin Durant, Luka Dončić – những cái tên đáng nhớ.'
      ]
    },
    {
      q: ['lịch sử bóng rổ', 'ai phát minh bóng rổ', 'nguồn gốc bóng rổ'],
      a: [
        'Bóng rổ được phát minh năm 1891 bởi James Naismith, một giáo viên thể dục tại Mỹ. 🇺🇸',
        'Ban đầu, trò chơi dùng giỏ đào và bóng đá.',
        'NBA – giải đấu chuyên nghiệp lớn nhất – được thành lập năm 1946.'
      ]
    },
    {
      q: ['chiều cao trung bình', 'cầu thủ cao nhất', 'yếu tố chiều cao'],
      a: [
        'Chiều cao trung bình của cầu thủ NBA khoảng 1m98.',
        'Cầu thủ cao nhất từng thi đấu là Gheorghe Mureșan (2m31). 😲',
        'Chiều cao là lợi thế lớn trong bóng rổ, đặc biệt ở vị trí trung phong.'
      ]
    },
    {
      q: ['chào', 'hello', 'hi'],
      a: ['Xin chào cậu!', 'Rất vui được gặp lại cậu!', 'Hello! Muốn nói chuyện về bóng rổ chứ? 🏀']
    },
    {
      q: ['cảm ơn', 'thanks', 'thank you'],
      a: ['Không có gì 😄', 'Rất vui được giúp bạn!', 'Cảm ơn bạn đã trò chuyện cùng mình! 🙌']
    },
    {
      q: ['tạm biệt', 'bye', 'goodbye'],
      a: ['Tạm biệt nha! Hẹn gặp lại trong trận bóng sau 🏀', 'Bye bye 👋', 'Giữ năng lượng và đam mê nhé! 🔥']
    }
  ];

  // --- Fuse.js tìm kiếm mờ ---
  const fuse = new Fuse(
    data.flatMap(d => d.q.map(q => ({ q, a: d.a }))),
    { keys: ['q'], threshold: 0.4 }
  );

  // --- Hàm thêm tin nhắn ---
  function append(text, who) {
    const d = document.createElement('div');
    d.className = 'message ' + (who === 'user' ? 'user' : 'bot');
    d.textContent = text;
    messages.appendChild(d);
    messages.scrollTop = messages.scrollHeight;
  }

  // --- Hàm chọn ngẫu nhiên ---
  const pick = arr => arr[Math.floor(Math.random() * arr.length)];

  // --- Hiệu ứng gõ trả lời ---
  function typeEffect(text) {
    let i = 0;
    const d = document.createElement('div');
    d.className = 'message bot';
    messages.appendChild(d);
    const interval = setInterval(() => {
      d.textContent += text[i];
      messages.scrollTop = messages.scrollHeight;
      i++;
      if (i >= text.length) clearInterval(interval);
    }, 25);
  }

  // --- Chào tự động ---
  let greeted = false;
  function autoGreet() {
    if (!greeted && win) {
      greeted = true;
      setTimeout(() => {
        append('🏀 Xin chào! Mình là trợ lý bóng rổ. Muốn tìm hiểu gì hôm nay nè?', 'bot');
      }, 500);
    }
  }

  // --- Sự kiện mở/đóng ---
  btn?.addEventListener('click', () => {
    if (!win) return;
    const hidden = win.classList.toggle('hidden');
    win.style.display = hidden ? 'none' : 'flex';
    if (!hidden) autoGreet();
  });

  close?.addEventListener('click', () => {
    if (!win) return;
    win.classList.add('hidden');
    win.style.display = 'none';
  });

  // --- Gửi tin nhắn ---
  send?.addEventListener('click', () => {
    const t = input.value.trim();
    if (!t) return;
    append(t, 'user');
    input.value = '';

    setTimeout(() => {
      const res = fuse.search(t);
      if (res.length > 0) {
        typeEffect(pick(res[0].item.a));
      } else {
        typeEffect('Xin lỗi 😅 mình chưa có thông tin đó, nhưng mình sẽ học thêm!');
      }
    }, 400);
  });

  input?.addEventListener('keypress', e => {
    if (e.key === 'Enter') send.click();
  });
});
