const lengthSlider = document.getElementById("password-length");
const lengthValue = document.getElementById("length-value");
const manualCheckbox = document.getElementById("manualis");
const aiCheckbox = document.getElementById("ai");
const methodError = document.getElementById("method-error");
const generateButton = document.getElementById("generate-password");
const copyButton = document.getElementById("copy-password");
const generatorResult = document.getElementById("generator-result");
const generatedPassword = document.getElementById("generated-password");
const generatorMessage = document.getElementById("generator-message");
const strengthText = document.getElementById("strength-text");
const strengthScore = document.getElementById("strength-score");
const strengthBar = document.getElementById("strength-bar");
let generalasFolyamatban = false;

// Jelszóhossz megjelenítése
lengthSlider.addEventListener("input", function () {
    lengthValue.textContent = lengthSlider.value + " karakter";
    eredmenyTorlese();
});

// Korábbi eredmény törlése
function eredmenyTorlese() {
    generatedPassword.value = "";
    generatorResult.hidden = true;
    generatorMessage.hidden = true;
}

// Ellenőrzési módszerek kezelése
function modszerekEllenorzese() {
    const kivalasztva =
        manualCheckbox.checked ||
        (!aiCheckbox.disabled && aiCheckbox.checked);
    generateButton.disabled =
        !kivalasztva || generalasFolyamatban;
    methodError.hidden = kivalasztva;
}
manualCheckbox.addEventListener("change", function () {
    eredmenyTorlese();
    modszerekEllenorzese();
});
aiCheckbox.addEventListener("change", function () {
    eredmenyTorlese();
    modszerekEllenorzese();
});

// Jelszógenerálás
generateButton.addEventListener("click", async function () {
    generalasFolyamatban = true;
    eredmenyTorlese();
    modszerekEllenorzese();
    const hossz = Number(lengthSlider.value);
    const manualis = manualCheckbox.checked;
    const ai = aiCheckbox.checked;
    try {
        const response = await fetch("/api/generate-password", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({hossz: hossz, manualis: manualis,ai: ai})
        });
        const adatok = await response.json();
        if (!response.ok) {
            throw new Error(
                adatok.error || "Sikertelen generálás!"
            );
        }

        // Időközben módosított beállítások ellenőrzése
        if (
            Number(lengthSlider.value) !== hossz ||
            manualCheckbox.checked !== manualis ||
            aiCheckbox.checked !== ai
        ) {
            return;
        }
        generatedPassword.value = adatok.jelszo;
        const eredmeny = adatok.eredmeny;
        strengthText.textContent = eredmeny.erosseg;
        strengthScore.textContent = eredmeny.pontszam + "/" +eredmeny.max_pontszam + " pont";
        strengthBar.style.width =eredmeny.szazalek + "%";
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
        generatorResult.hidden = false;
        generatorMessage.hidden = false;
        generatorMessage.textContent ="Sikeres jelszógenerálás!";
        generatorMessage.style.color = "#22c55e";
    } catch (error) {
        generatorMessage.hidden = false;
        generatorMessage.textContent ="Nem sikerült jelszót generálni!";
        generatorMessage.style.color = "#ef4444";
    } finally {
        generalasFolyamatban = false;
        modszerekEllenorzese();
    }
});

// Jelszó másolása
copyButton.addEventListener("click", async function () {
    if (!generatedPassword.value) {
        return;
    }
    try {
        await navigator.clipboard.writeText(
            generatedPassword.value
        );
        generatorMessage.hidden = false;
        generatorMessage.textContent ="A jelszó a vágólapra került!";
        generatorMessage.style.color = "#22c55e";
    } catch (error) {
        generatedPassword.select();
        generatorMessage.hidden = false;
        generatorMessage.textContent ="A másolás nem sikerült. Használd a Ctrl + C billentyűket!";
        generatorMessage.style.color = "#f59e0b";
    }
});

// Kezdeti állapot
modszerekEllenorzese();