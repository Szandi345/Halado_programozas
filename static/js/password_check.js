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
const generateButton = document.getElementById("generate-password");
const togglePassword = document.getElementById("toggle-password");
const generatorMessage = document.getElementById("generator-message");
let generalasFolyamatban = false;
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
    generateButton.disabled =
        !kivalasztva || generalasFolyamatban;
    methodError.hidden = kivalasztva;
    clearTimeout(timer);
    if (controller) {
        controller.abort();
    }
    strengthContainer.hidden = true;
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

//Jelszó megjelenítése és elrejtése
togglePassword.addEventListener("click", function () {

    if (passwordInput.type === "password") {
        passwordInput.type = "text";
        togglePassword.textContent = "Elrejt";
    } else {
        passwordInput.type = "password";
        togglePassword.textContent = "Mutat";
    }

});

//Jelszógeneráló gomb működése
generateButton.addEventListener("click", async function () {
    generalasFolyamatban = true;
    generateButton.disabled = true;
    generatorMessage.hidden = true;
    const eredetiJelszo = passwordInput.value;
    const manualis = manualCheckbox.checked;
    const ai = aiCheckbox.checked;

    try {
        const response = await fetch("/api/generate-password", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({manualis: manualis, ai: ai
            })
        });
        const adatok = await response.json();

        if (!response.ok) {
            throw new Error(adatok.error || "Sikertelen generálás!");
        }

        // Ne írjuk felül az időközben módosított jelszót
        if (
            passwordInput.value !== eredetiJelszo ||
            manualCheckbox.checked !== manualis ||
            aiCheckbox.checked !== ai
        ) {
            return;
        }

        // Generált jelszó beillesztése
        passwordInput.value = adatok.jelszo;

        // Dinamikus erősségjelző frissítése
        passwordInput.dispatchEvent(new Event("input"));
        generatorMessage.hidden = false;
        generatorMessage.textContent = "Sikeres jelszógenerálás!";
        generatorMessage.style.color = "#22c55e";
    } catch (error) {
        generatorMessage.hidden = false;
        generatorMessage.textContent = "Nem sikerült jelszót generálni!";
        generatorMessage.style.color = "#ef4444";

    } finally {
        generalasFolyamatban = false;
        generateButton.disabled =
            !manualCheckbox.checked &&
            (aiCheckbox.disabled || !aiCheckbox.checked);
    }
});

passwordInput.addEventListener("input", function () {
    generatorMessage.hidden = true;
});