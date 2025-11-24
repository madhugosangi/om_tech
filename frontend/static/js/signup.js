document.getElementById("signupForm").addEventListener("submit", async (e) => {
    e.preventDefault();

    const name = document.getElementById("name").value;
    const email = document.getElementById("email").value;
    const password = document.getElementById("password").value;

    const response = await fetch("http://127.0.0.1:5000/api/signup", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ name, email, password })
    });

    const data = await response.json();
    const msg = document.getElementById("msg");

    if (response.ok) {
        msg.style.color = "green";
        msg.textContent = "Signup successful! Redirecting...";
        setTimeout(() => window.location.href = "login.html", 1500);
    } else {
        msg.style.color = "red";
        msg.textContent = data.error || "Signup failed";
    }
});
