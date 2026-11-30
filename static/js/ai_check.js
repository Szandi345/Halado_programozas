const aiPasswordInput =
    document.getElementById("jelszo") || document.getElementById("uj_jelszo");
const aiStrengthContainer =
    document.getElementById("ai-password-strength") ||
    document.getElementById("password-strength");
const aiStrengthBar =
    document.getElementById("ai-strength-bar") ||
    document.getElementById("strength-bar");
const aiStrengthText =
    document.getElementById("ai-strength-text") ||
    document.getElementById("strength-text");
const aiStrengthScore =
    document.getElementById("ai-strength-score") ||
    document.getElementById("strength-score");
const aiSuggestions =
    document.getElementById("ai-password-suggestions") ||
    document.getElementById("password-suggestions");
const aiProbabilities = document.getElementById("ai-probabilities");

let aiTimer;
let aiController;

function erossegSzin(cimke) {
    const normalizalt = (cimke || "").toLowerCase();
    if (normalizalt === "gyenge") {
        return "#ef4444";
    }
    if (normalizalt === "közepes" || normalizalt === "kozepes") {
        return "#f59e0b";
    }
    return "#22c55e";
}

function cimkeFormazas(cimke) {
    const normalizalt = (cimke || "").toLowerCase();
    if (normalizalt === "gyenge") return "Gyenge";
    if (normalizalt === "közepes" || normalizalt === "kozepes") return "Közepes";
    if (normalizalt === "erős" || normalizalt === "eros") return "Erős";
    return cimke || "Ismeretlen";
}

if (aiPasswordInput) {
    aiPasswordInput.addEventListener("input", function () {
        clearTimeout(aiTimer);
        if (aiController) {
            aiController.abort();
        }
        const jelszo = aiPasswordInput.value;
        if (aiStrengthContainer) {
            aiStrengthContainer.hidden = true;
        }
        if (jelszo.length === 0) {
            return;
        }
        aiTimer = setTimeout(function () {
            aiEllenorzes(jelszo);
        }, 300);
    });
}

async function aiEllenorzes(jelszo) {
    if (aiController) {
        aiController.abort();
    }
    aiController = new AbortController();

    try {
        const response = await fetch("/api/ai-check", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                jelszo: jelszo
            }),
            signal: aiController.signal
        });

        if (!response.ok) {
            throw new Error("Sikertelen AI-ellenőrzés!");
        }

        const eredmeny = await response.json();
        if (!aiPasswordInput || aiPasswordInput.value !== jelszo) {
            return;
        }

        const cimkeSzoveg = cimkeFormazas(eredmeny.erosseg || eredmeny.cimke);
        const szin = eredmeny.tiltott ? "#ef4444" : erossegSzin(cimkeSzoveg);

        // Ha van külön szigorúbb/összehasonlított eredmény, azt is figyelembe vehetjük
        const szazalek =
            typeof eredmeny.szazalek === "number"
                ? Math.max(0, Math.min(100, eredmeny.szazalek))
                : 50;

        if (aiStrengthContainer) {
            aiStrengthContainer.hidden = false;
        }
        if (aiStrengthText) {
            aiStrengthText.textContent = eredmeny.tiltott
                ? `${cimkeSzoveg} (Tiltólistás!)`
                : cimkeSzoveg;
            aiStrengthText.style.color = szin;
        }
        if (aiStrengthScore) {
            if (typeof eredmeny.magabiztossag === "number") {
                aiStrengthScore.textContent = `${eredmeny.magabiztossag.toFixed(1)}% AI`;
            } else if (eredmeny.szigorubb_erosseg) {
                aiStrengthScore.textContent = `Szigorúbb: ${cimkeFormazas(eredmeny.szigorubb_erosseg)}`;
            } else {
                aiStrengthScore.textContent = "";
            }
        }
        if (aiStrengthBar) {
            aiStrengthBar.style.width = `${szazalek}%`;
            aiStrengthBar.style.backgroundColor = szin;
        }

        // Osztály-valószínűségek megjelenítése, ha van ilyen elem a HTML-ben
        if (aiProbabilities && eredmeny.valoszinusegek) {
            const p = eredmeny.valoszinusegek;
            const gyenge = p.gyenge ?? 0;
            const kozepes = p.kozepes ?? p["közepes"] ?? 0;
            const eros = p.eros ?? p["erős"] ?? 0;
            aiProbabilities.textContent = `Gyenge: ${gyenge}% | Közepes: ${kozepes}% | Erős: ${eros}%`;
        }

        // Javítási javaslatok
        if (aiSuggestions) {
            aiSuggestions.replaceChildren();
            const javaslatok = Array.isArray(eredmeny.javaslatok) ? eredmeny.javaslatok : [];
            javaslatok.forEach(function (javaslat) {
                const li = document.createElement("li");
                li.textContent = javaslat;
                aiSuggestions.appendChild(li);
            });
        }
    } catch (error) {
        if (error.name === "AbortError") {
            return;
        }
        if (!aiPasswordInput || aiPasswordInput.value !== jelszo) {
            return;
        }
        if (aiStrengthContainer) {
            aiStrengthContainer.hidden = false;
        }
        if (aiStrengthText) {
            aiStrengthText.textContent = "Az AI-ellenőrzés nem sikerült!";
            aiStrengthText.style.color = "#ef4444";
        }
        if (aiStrengthScore) {
            aiStrengthScore.textContent = "";
        }
        if (aiStrengthBar) {
            aiStrengthBar.style.width = "0%";
        }
        if (aiProbabilities) {
            aiProbabilities.textContent = "";
        }
        if (aiSuggestions) {
            aiSuggestions.replaceChildren();
        }
    }
}