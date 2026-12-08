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
const manualResult = document.getElementById("register-manual-result");
const aiResult = document.getElementById("register-ai-result");
let timer;
let controller;
let keresAzonosito = 0;
let generalasFolyamatban = false;

const kategoriak = ["gyenge", "kozepes", "eros"];
const nevek = {
    gyenge: "Gyenge",
    kozepes: "Közepes",
    eros: "Erős"
};
const szinek = {
    gyenge: "#ef4444",
    kozepes: "#f59e0b",
    eros: "#22c55e"
};
const szazalekok = {
    gyenge: 25,
    kozepes: 65,
    eros: 100
};

// API-kérés
async function apiKeres(url, adatok, signal) {
    const response = await fetch(url, {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        cache: "no-store",
        body: JSON.stringify(adatok),
        signal: signal
    });
    const eredmeny = await response.json();
    if (!response.ok) {
        throw new Error(
            eredmeny.error || "Sikertelen kérés!"
        );
    }
    return eredmeny;
}

// Korábbi eredmények törlése
function eredmenyTorlese() {
    strengthContainer.hidden = true;
    strengthText.textContent = "";
    strengthScore.textContent = "";
    strengthBar.style.width = "0%";
    manualResult.textContent = "";
    aiResult.textContent = "";
    suggestions.replaceChildren();
}

// Gombok állapotának frissítése
function gombokFrissitese() {
    const kivalasztva =
        manualCheckbox.checked ||
        aiCheckbox.checked;
    methodError.hidden = kivalasztva;
    submitButton.disabled =
        !kivalasztva || generalasFolyamatban;
    generateButton.disabled =
        !kivalasztva || generalasFolyamatban;
}

// Ellenőrzés ütemezése
function ellenorzesInditasa() {
    clearTimeout(timer);
    keresAzonosito++;
    if (controller) {
        controller.abort();
    }
    eredmenyTorlese();
    gombokFrissitese();
    const jelszo = passwordInput.value;
    const manualis = manualCheckbox.checked;
    const ai = aiCheckbox.checked;
    if (!jelszo || (!manualis && !ai)) {
        return;
    }
    const azonosito = keresAzonosito;
    timer = setTimeout(function () {
        ellenorzes(
            jelszo,
            manualis,
            ai,
            azonosito
        );
    }, 400);
}

// Manuális és AI-ellenőrzés
async function ellenorzes(jelszo, manualis, ai, azonosito) {
    controller = new AbortController();
    const signal = controller.signal;
    try {
        const [manualisAdat, aiAdat] = await Promise.all([
            manualis
                ? apiKeres(
                    "/api/manual-check",
                    {jelszo},
                    signal
                )
                : Promise.resolve(null),
            ai
                ? apiKeres(
                    "/api/ai-check",
                    {jelszo},
                    signal
                )
                : Promise.resolve(null)
        ]);
        if (azonosito !== keresAzonosito) {
            return;
        }
        const szintek = [];
        const javaslatok = new Set();
        let tiltott = false;

        // Manuális eredmény
        if (manualisAdat) {
            szintek.push(
                kategoriak.indexOf(manualisAdat.cimke)
            );
            tiltott = tiltott || manualisAdat.tiltott;
            manualResult.textContent =
                "Manuális: " +
                manualisAdat.erosseg + " – " +
                manualisAdat.pontszam + "/" +
                manualisAdat.max_pontszam + " pont";
            (manualisAdat.javaslatok || []).forEach(
                j => javaslatok.add(j)
            );
        }

        // AI-eredmény
        if (aiAdat) {
            if (!aiAdat.elerheto) {
                throw new Error("Az AI-modell nem érhető el!");
            }
            szintek.push(
                kategoriak.indexOf(aiAdat.cimke)
            );
            tiltott = tiltott || aiAdat.tiltott;
            aiResult.textContent =
                "AI: " + aiAdat.erosseg;
            if (
                !aiAdat.tiltott &&
                typeof aiAdat.magabiztossag === "number"
            ) {
                aiResult.textContent +=
                    " – " +
                    aiAdat.magabiztossag.toFixed(1) +
                    "% modellbecslés";
            }
            (aiAdat.javaslatok || []).forEach(
                j => javaslatok.add(j)
            );
        }

        // Ismeretlen kategória kezelése
        if (szintek.some(szint => szint < 0)) {
            throw new Error("Ismeretlen ellenőrzési eredmény!");
        }

        // Szigorúbb eredmény kiválasztása
        const szint = tiltott
            ? 0
            : Math.min(...szintek);
        const cimke = kategoriak[szint];
        strengthContainer.hidden = false;
        strengthText.textContent = tiltott
            ? "Gyenge – Tiltólistás!"
            : nevek[cimke];
        strengthText.style.color = szinek[cimke];
        strengthBar.style.width =
            szazalekok[cimke] + "%";
        strengthBar.style.backgroundColor =
            szinek[cimke];
        strengthScore.textContent =
            "Összesített értékelés";

        // Minimális jelszóhossz
        if (jelszo.length < 12) {

            javaslatok.add(
                "A regisztrációhoz legalább 12 karakter szükséges."
            );
        }

        // Javaslatok megjelenítése
        javaslatok.forEach(function (javaslat) {
            const li = document.createElement("li");
            li.textContent = javaslat;
            suggestions.appendChild(li);
        });
    } catch (error) {
        if (
            error.name === "AbortError" ||
            azonosito !== keresAzonosito
        ) {
            return;
        }
        eredmenyTorlese();
        strengthContainer.hidden = false;
        strengthText.textContent = error.message;
        strengthText.style.color = "#ef4444";
    }
}

// Eseménykezelők
passwordInput.addEventListener("input", function () {
    generatorMessage.hidden = true;
    ellenorzesInditasa();
});
manualCheckbox.addEventListener(
    "change",
    ellenorzesInditasa
);
aiCheckbox.addEventListener(
    "change",
    ellenorzesInditasa
);

// Jelszó megjelenítése és elrejtése
togglePassword.addEventListener("click", function () {
    const rejtett = passwordInput.type === "password";
    passwordInput.type = rejtett
        ? "text"
        : "password";
    togglePassword.textContent = rejtett
        ? "Elrejt"
        : "Mutat";
});

// Jelszógenerálás
generateButton.addEventListener("click", async function () {

    if (generalasFolyamatban) {
        return;
    }
    generalasFolyamatban = true;
    generatorMessage.hidden = true;
    gombokFrissitese();
    const eredetiJelszo = passwordInput.value;
    const manualis = manualCheckbox.checked;
    const ai = aiCheckbox.checked;

    try {
        const adatok = await apiKeres(
            "/api/generate-password",
            {
                hossz: 20,
                manualis: manualis,
                ai: ai
            }
        );

        // Ne írjuk felül az időközben módosított adatokat
        if (
            passwordInput.value !== eredetiJelszo ||
            manualCheckbox.checked !== manualis ||
            aiCheckbox.checked !== ai
        ) {
            return;
        }
        passwordInput.value = adatok.jelszo;
        ellenorzesInditasa();
        generatorMessage.hidden = false;
        generatorMessage.textContent =
            "Sikeres jelszógenerálás!";
        generatorMessage.style.color = "#22c55e";

    } catch (error) {
        generatorMessage.hidden = false;
        generatorMessage.textContent = error.message;
        generatorMessage.style.color = "#ef4444";

    } finally {
        generalasFolyamatban = false;
        gombokFrissitese();
    }
});

// Kezdeti állapot
ellenorzesInditasa();