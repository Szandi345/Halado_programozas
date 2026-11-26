const passwordInput = document.getElementById("jelszo");
const strengthContainer = document.getElementById("password-strength");
const strengthBar = document.getElementById("strength-bar");
const strengthText = document.getElementById("strength-text");
const strengthScore = document.getElementById("strength-score");
const suggestions = document.getElementById("password-suggestions");
const manualCheckbox = document.getElementById("manualis");
const aiCheckbox = document.getElementById("ai");
const submitButton = document.getElementById("submit");
const methodError = document.getElementById("method-error");

let timer;
let controller;

passwordInput.addEventListener("input", function () {
    clearTimeout(timer);
    if (controller) {
        controller.abort();
    }
    const jelszo = passwordInput.value;
    strengthContainer.hidden = true;
    if (jelszo.length === 0 || !manualCheckbox.checked) {
        return;
    }
    timer = setTimeout(function () {
        ellenorzes(jelszo);
    }, 300);
});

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
            throw new Error("Sikertelen ellenőrzés");
        }
        const eredmeny = await response.json();
        if (passwordInput.value !== jelszo || !manualCheckbox.checked) {
            return;
        }
        strengthContainer.hidden = false;
        strengthText.textContent = eredmeny.erosseg;
        strengthScore.textContent =
            eredmeny.pontszam + "/" +
            eredmeny.max_pontszam + " pont";
        strengthBar.style.width =
            eredmeny.szazalek + "%";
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
        if (passwordInput.value !== jelszo || !manualCheckbox.checked) {
            return;
        }
        strengthContainer.hidden = false;
        strengthText.textContent = "Az ellenőrzés nem sikerült.";
        strengthText.style.color = "#ef4444";
        strengthScore.textContent = "";
        strengthBar.style.width = "0%";
        suggestions.replaceChildren();
    }
}

// Ellenőrzési módszerek kiválasztása

function modszerekEllenorzese() {
    const kivalasztva =
        manualCheckbox.checked ||
        (!aiCheckbox.disabled && aiCheckbox.checked);
    submitButton.disabled = !kivalasztva;
    methodError.hidden = kivalasztva;

    // Korábbi ellenőrzés megszakítása
    clearTimeout(timer);
    if (controller) {
        controller.abort();
    }
    strengthContainer.hidden = true;

    // Manuális ellenőrzés frissítése
    if (manualCheckbox.checked && passwordInput.value.length > 0) {
        ellenorzes(passwordInput.value);
    }

}
manualCheckbox.addEventListener(
    "change",
    modszerekEllenorzese
);
aiCheckbox.addEventListener(
    "change",
    modszerekEllenorzese
);

// Kezdeti állapot beállítása
modszerekEllenorzese();