document.addEventListener("DOMContentLoaded", function () {
    console.log("AI JavaScript sikeresen betöltve!");
const passwordInput = document.getElementById("ai-jelszo");
const toggleButton = document.getElementById("ai-toggle-password");
const strengthContainer = document.getElementById("ai-password-strength");
const strengthText = document.getElementById("ai-strength-text");
const strengthScore = document.getElementById("ai-strength-score");
const strengthBar = document.getElementById("ai-strength-bar");
const statusText = document.getElementById("ai-status");
const probabilities = document.getElementById("ai-probabilities");
const suggestionsContainer =
    document.getElementById("ai-suggestions-container");
const suggestions =
    document.getElementById("ai-password-suggestions");
let timer;
let controller;
let keresAzonosito = 0;

// Erősségi kategóriák
const kategoriak = {
    gyenge: {
        nev: "Gyenge",
        szin: "#ef4444",
        szazalek: 25
    },
    kozepes: {
        nev: "Közepes",
        szin: "#f59e0b",
        szazalek: 65
    },
    eros: {
        nev: "Erős",
        szin: "#22c55e",
        szazalek: 100
    }
};

// Jelszó megjelenítése és elrejtése
toggleButton.addEventListener("click", function () {
    const rejtett = passwordInput.type === "password";
    passwordInput.type = rejtett ? "text" : "password";
    toggleButton.textContent =
        rejtett ? "Elrejt" : "Mutat";
});

// Állapotüzenet megjelenítése
function allapotMegjelenitese(szoveg, szin) {
    statusText.hidden = false;
    statusText.textContent = szoveg;
    statusText.style.color = szin;
}

// Korábbi eredmények törlése
function eredmenyTorlese() {
    strengthContainer.hidden = true;
    probabilities.hidden = true;
    suggestionsContainer.hidden = true;
    statusText.hidden = true;
    strengthText.textContent = "";
    strengthScore.textContent = "";
    strengthBar.style.width = "0%";
    suggestions.replaceChildren();
}

// Jelszó változásának figyelése
passwordInput.addEventListener("input", function () {

    clearTimeout(timer);
    keresAzonosito++;
    if (controller) {
        controller.abort();
    }
    eredmenyTorlese();
    const jelszo = passwordInput.value;
    const azonosito = keresAzonosito;
    if (!jelszo.length) {
        return;
    }
    timer = setTimeout(function () {
        aiEllenorzes(jelszo, azonosito);
    }, 400);
});

// Modellbecslés megjelenítése
function valoszinusegMegjelenitese(id, ertek, szin) {
    const value = document.getElementById(
        "ai-" + id + "-value"
    );
    const bar = document.getElementById(
        "ai-" + id + "-bar"
    );
    const szazalek = Math.max(
        0,
        Math.min(100, Number(ertek) || 0)
    );
    value.textContent = szazalek.toFixed(1) + "%";
    bar.style.width = szazalek + "%";
    bar.style.height = "100%";
    bar.style.backgroundColor = szin;
    bar.style.borderRadius = "inherit";
}

// AI eredmények megjelenítése
function eredmenyMegjelenitese(eredmeny) {
    const kategoria = kategoriak[eredmeny.cimke];
    if (!kategoria) {
        throw new Error("Ismeretlen AI-eredmény!");
    }
    strengthContainer.hidden = false;
    strengthText.textContent = eredmeny.tiltott
        ? "Gyenge – Tiltólistás!"
        : kategoria.nev;
    strengthText.style.color = kategoria.szin;
    strengthBar.style.width =
        kategoria.szazalek + "%";
    strengthBar.style.backgroundColor =
        kategoria.szin;

    // Tiltólistás jelszónál nem jelenítünk meg
    // félreérthető összesített magabiztosságot.
    if (
        !eredmeny.tiltott &&
        typeof eredmeny.magabiztossag === "number"
    ) {
        strengthScore.textContent =
            eredmeny.magabiztossag.toFixed(1) +
            "% modellbecslés";
    } else {
        strengthScore.textContent = "";
    }

    // Osztályonkénti modellbecslések
    const p = eredmeny.valoszinusegek || {};
    if (Object.keys(p).length > 0) {
        probabilities.hidden = false;
        valoszinusegMegjelenitese(
            "weak",
            p.gyenge,
            "#ef4444"
        );
        valoszinusegMegjelenitese(
            "medium",
            p.kozepes,
            "#f59e0b"
        );
        valoszinusegMegjelenitese(
            "strong",
            p.eros,
            "#22c55e"
        );
    }

    // Javítási javaslatok
    suggestions.replaceChildren();
    const javaslatok = Array.isArray(eredmeny.javaslatok)
        ? eredmeny.javaslatok
        : [];

    if (javaslatok.length > 0) {
        suggestionsContainer.hidden = false;
        javaslatok.forEach(function (javaslat) {
            const li = document.createElement("li");
            li.textContent = javaslat;
            suggestions.appendChild(li);
        });
    }
    statusText.hidden = true;
}

// AI-ellenőrzés végrehajtása
async function aiEllenorzes(jelszo, azonosito) {

    controller = new AbortController();
    allapotMegjelenitese(
        "AI-ellenőrzés folyamatban...",
        "#94a3b8"
    );

    try {
        const response = await fetch(
            "/api/ai-check",
            {
                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },
                cache: "no-store",
                body: JSON.stringify({
                    jelszo: jelszo
                }),
                signal: controller.signal
            }
        );
        const eredmeny = await response.json();

        // Elavult válasz figyelmen kívül hagyása
        if (azonosito !== keresAzonosito) {
            return;
        }
        if (!response.ok || !eredmeny.elerheto) {
            throw new Error(
                eredmeny.error ||
                "Az AI-modell nem érhető el!"
            );
        }
        eredmenyMegjelenitese(eredmeny);

    } catch (error) {
        if (
            error.name === "AbortError" ||
            azonosito !== keresAzonosito
        ) {
            return;
        }
        eredmenyTorlese();
        allapotMegjelenitese(
            error.message || "Sikertelen AI-ellenőrzés!",
            "#ef4444"
        );
    }
}
});