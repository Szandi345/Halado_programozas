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
const manualResult = document.getElementById("manual-result");
const manualResultText = document.getElementById("manual-result-text");
const aiResult = document.getElementById("ai-result");
const aiResultText = document.getElementById("ai-result-text");
let generalasFolyamatban = false;

// Erősségi kategóriák
const kategoriak = {
    gyenge: "Gyenge",
    kozepes: "Közepes",
    eros: "Erős"
};

// Üzenet megjelenítése
function uzenetMegjelenitese(szoveg, szin) {
    generatorMessage.hidden = false;
    generatorMessage.textContent = szoveg;
    generatorMessage.style.color = szin;
}

// Korábbi eredmény törlése
function eredmenyTorlese() {
    generatedPassword.value = "";
    generatorResult.hidden = true;
    generatorMessage.hidden = true;
    manualResult.hidden = true;
    aiResult.hidden = true;
    manualResultText.textContent = "";
    aiResultText.textContent = "";
    strengthText.textContent = "";
    strengthScore.textContent = "";
    strengthBar.style.width = "0%";
}

// Jelszóhossz megjelenítése
lengthSlider.addEventListener("input", function () {
    lengthValue.textContent =
        lengthSlider.value + " karakter";
    eredmenyTorlese();
});

// Ellenőrzési módszerek kezelése
function modszerekEllenorzese() {
    const kivalasztva =
        manualCheckbox.checked ||
        aiCheckbox.checked;
    generateButton.disabled =
        !kivalasztva || generalasFolyamatban;
    methodError.hidden = kivalasztva;
    lengthSlider.disabled = generalasFolyamatban;
    manualCheckbox.disabled = generalasFolyamatban;
    aiCheckbox.disabled = generalasFolyamatban;
    generateButton.textContent = generalasFolyamatban
        ? "Generálás folyamatban..."
        : "⟳ Jelszó generálása";
}

manualCheckbox.addEventListener("change", function () {
    eredmenyTorlese();
    modszerekEllenorzese();
});

aiCheckbox.addEventListener("change", function () {

    eredmenyTorlese();
    modszerekEllenorzese();
});

// Összesített erősség megjelenítése
function erossegMegjelenitese(eredmeny) {
    const szint = eredmeny.szigorubb_szint;
    const cimke = eredmeny.szigorubb_cimke;
    const szinek = {
        0: "#ef4444",
        1: "#f59e0b",
        2: "#22c55e"
    };
    const szazalekok = {
        0: 25,
        1: 65,
        2: 100
    };

    const szin = szinek[szint] || "#94a3b8";
    strengthText.textContent =
        kategoriak[cimke] || "Ismeretlen";
    strengthText.style.color = szin;
    strengthBar.style.width =
        (szazalekok[szint] || 0) + "%";
    strengthBar.style.backgroundColor = szin;
    strengthScore.textContent = "Összesített értékelés";
}

// Manuális és AI eredmények megjelenítése
function reszletesEredmenyek(eredmeny) {

    if (eredmeny.manualis) {
        const manualis = eredmeny.manualis;
        manualResult.hidden = false;
        manualResultText.textContent =
            manualis.erosseg + " – " +
            manualis.pontszam + "/" +
            manualis.max_pontszam + " pont";
    }

    if (eredmeny.ai && eredmeny.ai.elerheto) {
        const ai = eredmeny.ai;
        aiResult.hidden = false;
        const valoszinusegek =
            ai.valoszinusegek || {};
        const valoszinuseg =
            valoszinusegek[ai.cimke];
        let szoveg =
            kategoriak[ai.cimke] || "Ismeretlen";

        if (typeof valoszinuseg === "number") {

            szoveg +=
                " – modellbecslés: " +
                valoszinuseg.toFixed(1) + "%";
        }
        aiResultText.textContent = szoveg;
    }
}

// Jelszógenerálás
generateButton.addEventListener("click", async function () {
    if (generalasFolyamatban) {
        return;
    }
    generalasFolyamatban = true;
    eredmenyTorlese();
    modszerekEllenorzese();
    const hossz = Number(lengthSlider.value);
    const manualis = manualCheckbox.checked;
    const ai = aiCheckbox.checked;

    try {

        const response = await fetch(
            "/api/generate-password",
            {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                cache: "no-store",
                body: JSON.stringify({
                    hossz: hossz,
                    manualis: manualis,
                    ai: ai
                })
            }
        );

        const adatok = await response.json();
        if (!response.ok) {
            throw new Error(
                adatok.error ||
                "Sikertelen jelszógenerálás!"
            );
        }
        generatedPassword.value = adatok.jelszo;
        erossegMegjelenitese(adatok.eredmeny);
        reszletesEredmenyek(adatok.eredmeny);
        generatorResult.hidden = false;
        uzenetMegjelenitese(
            "Sikeres jelszógenerálás!",
            "#22c55e"
        );

    } catch (error) {
        uzenetMegjelenitese(
            error.message || "Nem sikerült jelszót generálni!",
            "#ef4444"
        );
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
        uzenetMegjelenitese(
            "A jelszó a vágólapra került!",
            "#22c55e"
        );

    } catch (error) {
        generatedPassword.select();
        uzenetMegjelenitese(
            "A másolás nem sikerült. Használd a Ctrl + C billentyűket!",
            "#f59e0b"
        );
    }
});

// Kezdeti állapot
modszerekEllenorzese();