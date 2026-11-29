const passwordInput = document.getElementById("jelszo") || document.getElementById("uj_jelszo");
const strengthContainer = document.getElementById("password-strength");
const strengthBar = document.getElementById("strength-bar");
const strengthText = document.getElementById("strength-text");
const strengthScore = document.getElementById("strength-score");
const suggestions = document.getElementById("password-suggestions");
const togglePassword = document.getElementById("toggle-password");
let timer;
let controller;

// Jelszó megjelenítése és elrejtése
if (togglePassword) {
    togglePassword.addEventListener("click", function () {
        if (passwordInput.type === "password") {
            passwordInput.type = "text";
            togglePassword.textContent = "Elrejt";
        } else {
            passwordInput.type = "password";
            togglePassword.textContent = "Mutat";
        }
    });
}

// Dinamikus jelszóellenőrzés
passwordInput.addEventListener("input", function () {
    clearTimeout(timer);
    if (controller) {
        controller.abort();
    }
    const jelszo = passwordInput.value;
    strengthContainer.hidden = true;
    if (jelszo.length === 0) {
        return;
    }
    timer = setTimeout(function () {
        ellenorzes(jelszo);
    }, 300);
});

// Kommunikáció a Flask API-val
async function ellenorzes(jelszo) {
    controller = new AbortController();
    try {
        const response = await fetch("/api/manual-check", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                jelszo: jelszo
            }),
            signal: controller.signal
        });
        if (!response.ok) {
            throw new Error("Sikertelen ellenőrzés!");
        }
        const eredmeny = await response.json();
        if (passwordInput.value !== jelszo) {
            return;
        }
        strengthContainer.hidden = false;
        strengthText.textContent = eredmeny.erosseg;
        strengthScore.textContent =eredmeny.pontszam + "/" +eredmeny.max_pontszam + " pont";
        strengthBar.style.width = eredmeny.szazalek + "%";

        // Erősséghez tartozó szín
        let szin;
        if (eredmeny.erosseg === "Gyenge") {
            szin = "#ef4444";
        } else if (eredmeny.erosseg === "Közepes") {
            szin = "#f59e0b";
        } else {
            szin = "#22c55e";
        }
        strengthBar.style.backgroundColor = szin;
        strengthText.style.color = szin;

        // Javítási javaslatok
        suggestions.replaceChildren();
        eredmeny.javaslatok.forEach(function (javaslat) {
            const li = document.createElement("li");
            li.textContent = javaslat;
            suggestions.appendChild(li);
        });
    } catch (error) {
        if (error.name === "AbortError") {
            return;
        }
        if (passwordInput.value !== jelszo) {
            return;
        }
        strengthContainer.hidden = false;
        strengthText.textContent ="Az ellenőrzés nem sikerült!";
        strengthText.style.color = "#ef4444";
        strengthScore.textContent = "";
        strengthBar.style.width = "0%";
        suggestions.replaceChildren();
    }
}

// Profiloldali jelszavak megjelenítése és elrejtése

document.querySelectorAll(".profile-toggle").forEach(function (button) {
    button.addEventListener("click", function () {
        const input = document.getElementById(
            button.dataset.target
        );
        if (input.type === "password") {
            input.type = "text";
            button.textContent = "elrejt";
            button.setAttribute(
                "aria-label",
                "Jelszó elrejtése"
            );
        } else {
            input.type = "password";
            button.textContent = "mutat";
            button.setAttribute("aria-label","Jelszó megjelenítése");
        }
    });
});