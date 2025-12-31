let time = examTime * 60;

const timerElement = document.getElementById("timer");

const countdown = setInterval(() => {
    if (time <= 0) {
        clearInterval(countdown);
        document.getElementById("examForm").submit();
    } else {
        if (timerElement) {
            timerElement.innerText = time + " seconds remaining";
        }
        time--;
    }
}, 1000);