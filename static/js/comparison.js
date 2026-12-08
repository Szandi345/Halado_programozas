const passwordInput = document.getElementById("comparison-password");
const toggleButton = document.getElementById("comparison-toggle");
const compareButton = document.getElementById("comparison-button");
const results = document.getElementById("comparison-results");
const statusText = document.getElementById("comparison-status");
let ellenorzesFolyamatban = false;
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
    },
    ismeretlen: {
        nev: "Nem elérhető",
        szin: "#94a3b8",
        szazalek: 0
    }
};

// Jelszó megjelenítése és elrejtése
toggleButton.addEventListener("click", function () {
    const rejtett = passwordInput.type === "password";
    passwordInput.type = rejtett ? "text" : "password";
    toggleButton.textContent =
        rejtett ? "Elrejt" : "Mutat";
});

// Gomb állapotának frissítése
function gombFrissitese() {
    compareButton.disabled =
        ellenorzesFolyamatban ||
        passwordInput.value.length === 0;
    compareButton.textContent = ellenorzesFolyamatban
        ? "Ellenőrzés folyamatban..."
        : "Összehasonlítás";
}

// Jelszó változásának figyelése
passwordInput.addEventListener("input", function () {
    keresAzonosito++;
    results.hidden = true;
    statusText.hidden = true;
    gombFrissitese();
});

// Állapotüzenet
function allapotMegjelenitese(szoveg, szin) {
    statusText.hidden = false;
    statusText.textContent = szoveg;
    statusText.style.color = szin;
}

// Erősségjelző megjelenítése
function erossegMegjelenitese(prefix, cimke, szazalek = null) {

    const kategoria =
        kategoriak[cimke] || kategoriak.ismeretlen;

    const text = document.getElementById(
        prefix + "-strength"
    );
    const bar = document.getElementById(
        prefix + "-bar"
    );
    text.textContent = kategoria.nev;
    text.style.color = kategoria.szin;
    bar.style.backgroundColor = kategoria.szin;
    bar.style.width = (
        szazalek === null
            ? kategoria.szazalek
            : Math.max(0, Math.min(100, szazalek))
    ) + "%";
}

// Modellbecslések megjelenítése
function valoszinusegMegjelenitese(id, ertek, szin) {

    const szazalek = Math.max(
        0,
        Math.min(100, Number(ertek) || 0)
    );
    document.getElementById(
        id + "-value"
    ).textContent = szazalek.toFixed(1) + "%";
    const bar = document.getElementById(id + "-bar");
    bar.style.width = szazalek + "%";
    bar.style.backgroundColor = szin;
}

// Manuális eredmény
function manualisMegjelenitese(manualis) {
    erossegMegjelenitese(
        "manual",
        manualis.cimke,
        manualis.szazalek
    );
    document.getElementById("manual-score").textContent =
        manualis.pontszam + "/" +
        manualis.max_pontszam + " pont";
    const lista = document.getElementById(
        "manual-suggestions"
    );
    lista.replaceChildren();
    const javaslatok = manualis.javaslatok || [];

    if (javaslatok.length === 0) {
        const li = document.createElement("li");
        li.textContent = "A manuális ellenőrzés nem talált javítandó szabályt.";
        lista.appendChild(li);
        return;
    }
    javaslatok.forEach(function (javaslat) {
        const li = document.createElement("li");
        li.textContent = javaslat;
        lista.appendChild(li);
    });
}

// AI eredmény
function aiMegjelenitese(ai) {
    const probabilities =
        document.getElementById("ai-probabilities");
    const score = document.getElementById("ai-score");
    probabilities.hidden = true;
    score.textContent = "";
    if (!ai || !ai.elerheto) {
        erossegMegjelenitese("ai", "ismeretlen");
        score.textContent = "A modell nem érhető el";
        return;
    }
    erossegMegjelenitese("ai", ai.cimke);
    const p = ai.valoszinusegek || {};

    if (typeof p[ai.cimke] === "number") {
        score.textContent =
            p[ai.cimke].toFixed(1) + "% modellbecslés";
    }
    if (Object.keys(p).length === 0) {
        return;
    }
    probabilities.hidden = false;
    valoszinusegMegjelenitese(
        "weak", p.gyenge, "#ef4444"
    );
    valoszinusegMegjelenitese(
        "medium", p.kozepes, "#f59e0b"
    );
    valoszinusegMegjelenitese(
        "strong", p.eros, "#22c55e"
    );
}

// Összesített eredmény
function osszesitesMegjelenitese(adatok) {
    const agreement = document.getElementById(
        "comparison-agreement"
    );
    const accepted = document.getElementById(
        "comparison-accepted"
    );
    const blacklist = document.getElementById(
        "comparison-blacklist"
    );
    erossegMegjelenitese(
        "final",
        adatok.szigorubb_cimke
    );

    // A két módszer egyezésének vizsgálata
    if (!adatok.ai || !adatok.ai.elerheto) {
        agreement.textContent =
            "A két módszer jelenleg nem hasonlítható össze.";
        agreement.style.color = "#f59e0b";
    } else if (
        adatok.manualis.szint === adatok.ai.szint
    ) {
        agreement.textContent =
            "✓ A két ellenőrzési módszer eredménye megegyezik.";
        agreement.style.color = "#22c55e";
    } else {
        agreement.textContent =
            "⚠ A két ellenőrzési módszer eredménye eltér.";
        agreement.style.color = "#f59e0b";
    }

    // Regisztrációs feltételek
    if (adatok.tiltott) {
        accepted.textContent =
            "✗ A jelszó nem elfogadható.";
        accepted.style.color = "#ef4444";
    } else if (adatok.hiba) {
        accepted.textContent =
            "A jelszó teljes értékelése nem végezhető el.";
        accepted.style.color = "#f59e0b";
    } else if (adatok.megfelel_kozpepes_feltetelnek) {
        accepted.textContent =
            "✓ A jelszó teljesíti az erősségi feltételt.";
        accepted.style.color = "#22c55e";
    } else {
        accepted.textContent =
            "✗ A jelszó nem teljesíti az erősségi feltételt.";
        accepted.style.color = "#ef4444";
    }

    // Tiltólista
    blacklist.textContent = adatok.tiltott
        ? "✗ A jelszó szerepel a tiltólistán!"
        : "✓ A jelszó nem szerepel a tiltólistán.";
    blacklist.style.color = adatok.tiltott
        ? "#ef4444"
        : "#22c55e";
}


// Összehasonlítás indítása
compareButton.addEventListener("click", async function () {
    if (
        ellenorzesFolyamatban ||
        !passwordInput.value.length
    ) {
        return;
    }
    ellenorzesFolyamatban = true;
    const azonosito = ++keresAzonosito;
    const jelszo = passwordInput.value;
    results.hidden = true;
    gombFrissitese();
    allapotMegjelenitese(
        "Ellenőrzés folyamatban...",
        "#94a3b8"
    );

    try {
        const response = await fetch(
            "/api/comparison",
            {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                cache: "no-store",
                body: JSON.stringify({
                    jelszo: jelszo
                })
            }
        );
        const adatok = await response.json();
        if (azonosito !== keresAzonosito) {
            return;
        }
        if (!response.ok) {
            throw new Error(
                adatok.error ||
                "Sikertelen összehasonlítás!"
            );
        }

        manualisMegjelenitese(adatok.manualis);
        aiMegjelenitese(adatok.ai);
        osszesitesMegjelenitese(adatok);
        results.hidden = false;
        if (adatok.hiba) {

            allapotMegjelenitese(
                adatok.hiba,
                "#f59e0b"
            );

        } else {
            statusText.hidden = true;
        }

    } catch (error) {
        if (azonosito === keresAzonosito) {
            allapotMegjelenitese(
                error.message,
                "#ef4444"
            );
        }

    } finally {
        ellenorzesFolyamatban = false;
        gombFrissitese();
    }
});

// Kezdeti állapot
gombFrissitese();