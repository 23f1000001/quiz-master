// Counts down the quiz time and submits the answers when it runs out.
const timer = document.getElementById("timer");
const form = document.getElementById("quiz-form");
const endsAt = Date.now() + Number(timer.dataset.seconds) * 1000;

const tick = setInterval(() => {
    const left = Math.max(0, Math.round((endsAt - Date.now()) / 1000));
    timer.textContent = `${Math.floor(left / 60)}:${String(left % 60).padStart(2, "0")}`;
    timer.classList.toggle("ending", left <= 60);
    if (left === 0) {
        clearInterval(tick);
        form.submit();
    }
}, 1000);
