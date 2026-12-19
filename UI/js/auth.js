function getSafeNextUrl(formEl) {
    const raw = (formEl && formEl.dataset && formEl.dataset.next) || new URLSearchParams(window.location.search).get("next") || "";
    if (raw.startsWith("/") && !raw.startsWith("//")) {
        return raw;
    }
    return "";
}

const registerForm = document.getElementById("RegisterForum");
if (registerForm) {
    const roleSelect = document.getElementById("role");
    const inviteGroup = document.getElementById("invite-code-group");
    const confirmPassword = document.getElementById("confirm-password");
    const passwordInput = document.getElementById("password");
    const passwordError = document.getElementById("password-error");

    if (roleSelect && inviteGroup) {
        const toggleInvite = () => {
            inviteGroup.style.display = roleSelect.value === "teacher" ? "block" : "none";
        };
        roleSelect.addEventListener("change", toggleInvite);
        toggleInvite();
    }

    if (confirmPassword && passwordInput && passwordError) {
        confirmPassword.addEventListener("input", () => {
            if (confirmPassword.value.length >= passwordInput.value.length && confirmPassword.value !== passwordInput.value) {
                passwordError.textContent = "Passwords do not match.";
            } else {
                passwordError.textContent = "";
            }
        });
    }

    registerForm.addEventListener("submit", async (e) => {
        e.preventDefault();
        const email = document.getElementById("email").value.trim();
        const name = document.getElementById("username").value.trim();
        const password = passwordInput.value;
        const confirm = confirmPassword ? confirmPassword.value : password;
        const role = roleSelect ? roleSelect.value : "student";
        const inviteInput = document.getElementById("invite-code");
        const invite_code = inviteInput ? inviteInput.value.trim() || null : null;

        if (password !== confirm) {
            if (passwordError) passwordError.textContent = "Passwords do not match.";
            return;
        }
        if (passwordError) passwordError.textContent = "";

        try {
            const res = await fetch("/auth/register", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                credentials: "include",
                body: JSON.stringify({ name, email, password, role, invite_code }),
            });
            const data = await res.json();
            if (!res.ok) {
                const detail = Array.isArray(data.detail)
                    ? data.detail.map((d) => d.msg).join(", ")
                    : (data.detail || "Registration failed");
                if (passwordError) passwordError.textContent = detail;
                return;
            }
            const nextUrl = getSafeNextUrl(registerForm);
            window.location.href = nextUrl ? `/auth/login?next=${encodeURIComponent(nextUrl)}` : "/auth/login";
        } catch (err) {
            if (passwordError) passwordError.textContent = err.message || "Registration failed";
        }
    });
}

function handleCredentialResponse(response) {
    fetch("/auth/google", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        credentials: "include",
        body: JSON.stringify({ id_token: response.credential }),
    })
        .then((res) => res.json())
        .then((data) => {
            const nextUrl = getSafeNextUrl(document.getElementById("loginForum") || document.getElementById("RegisterForum"));
            if (nextUrl) {
                window.location.href = nextUrl;
            } else if (data.role === "student") {
                window.location.href = "/exam/my-attempts";
            } else {
                window.location.href = "/dashboard";
            }
        });
}

const loginForum = document.getElementById("loginForum");
if (loginForum) {
    const errorEl = document.getElementById("password-error");
    loginForum.addEventListener("submit", async (e) => {
        e.preventDefault();
        const email = document.getElementById("email").value.trim();
        const password = document.getElementById("password").value;

        try {
            const res = await fetch("/auth/login", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                credentials: "include",
                body: JSON.stringify({ email, password }),
            });
            const data = await res.json();
            if (!res.ok) {
                const msg = data.detail || "Login failed";
                if (errorEl) errorEl.textContent = msg;
                return;
            }
            const nextUrl = getSafeNextUrl(loginForum);
            if (nextUrl) {
                window.location.href = nextUrl;
            } else if (data.role === "student") {
                window.location.href = "/exam/my-attempts";
            } else {
                window.location.href = "/dashboard";
            }
        } catch (error) {
            if (errorEl) errorEl.textContent = error.message || "Login failed";
        }
    });
}

async function logout() {
    const response = await fetch("/auth/logout", {
        method: "POST",
        credentials: "include",
    });
    if (response.ok) {
        window.location.href = "/auth/login";
    }
}

const logoutBtn = document.getElementById("logoutBtn");
if (logoutBtn) {
    logoutBtn.addEventListener("click", () => {
        logout();
    });
}