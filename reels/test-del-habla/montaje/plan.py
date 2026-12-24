"""Tiempos y subtítulos del reel «test del habla» (partes 1 y 2 ya unidas en base.mov)."""
import json
S = "/tmp/claude-0/s/594132419426/scratchpad"
A_END = 30.70
END = 49.30
FREEZE = END - 1.5
def B(t):  # tiempo del clip 2 -> tiempo global (se recortó 8.78–9.04)
    return A_END + t if t < 8.78 else A_END + 8.78 + (t - 9.04)

KEY = set("""corazón ejercicio hablar aparato reloj test habla caminas cantar perfecto intensidad subir ritmo aire frase
velocidad calma dolor pecho mareo ahogo detente atención médica gratis funciona guarda caminata compártelo cuidar""".split())

def caps():
    load = lambda fn, f: [dict(w=x["w"], s=f(x["s"]), e=f(x["e"])) for x in json.load(open(fn))]
    wa = load(f"{S}/in/a.wav.words.json", lambda t: t)
    wb = load(f"{S}/in/b.wav.words.json", B)
    for i, x in enumerate(wa):
        if x["w"] == "tes":
            x["w"] = "test"; wa[i + 1]["w"] = "del"; wa[i + 2]["w"] = None; wa[i + 3]["w"] = "habla"
        if x["w"] == "como" and i == 0: x["w"] = "¿Cómo"
        if x["w"] == "corazón" and i < 12: x["w"] = "corazón?"
        if x["w"] == "debe": x["w"] = "debes"
        if x["w"] == "solo": x["w"] = "Solo"
    for i, x in enumerate(wb):
        if x["w"] == "una" and wb[i + 1]["w"] == "ojo": x["w"] = "un"; wb[i + 1]["w"] = "ahogo"
        if x["w"] == "buscan": x["w"] = "busca"
        if x["w"] == "que" and wb[i - 1]["w"] == "bueno": x["w"] = None; wb[i - 1]["w"] = "bueno:"
        if x["w"] == "si" and wb[i - 1]["w"] == "gratis,": x["w"] = None
        if x["w"] == "si" and wb[i - 1]["w"] == "gratis": x["w"] = None; wb[i - 1]["w"] = "gratis,"
    words = [x for x in wa + wb if x["w"]]
    G = "¿Cómo saber si|tu ejercicio es bueno|para tu corazón?|Solo necesitas hablar|y no necesitas|ningún aparato|ni un reloj|se llama|el test del habla|mientras caminas|o haces un ejercicio|intenta decir|una frase completa|si puedes hablar|pero no puedes cantar|vas perfecto|esa es la intensidad|que más cuida|tu corazón|si puedes cantar|sin esfuerzo|pues debes subir|un poquito el ritmo|y si te falta|el aire|y no logras|terminar la frase|baja la velocidad|tu corazón|te está pidiendo|calma|Ahora,|si sientes dolor|en el pecho,|mareo|o un ahogo|que no se te pasa,|detente|y busca|atención médica|inmediata.|Lo bueno:|es gratis,|lo llevas contigo|y funciona,|guarda este video|para tu próxima|caminata|y compártelo|con quien tenga|que cuidar|su corazón.".split("|")
    L, i = [], 0
    for g in G:
        n = len(g.split()); cur = words[i:i + n]
        assert [w["w"] for w in cur] == g.split(), (g, [w["w"] for w in cur]); i += n
        W = [dict(a=w["s"], b=w["e"], t=w["w"], k=w["w"].strip("¿?,.:!¡").lower() in KEY) for w in cur]
        L.append(dict(w=W, a=W[0]["a"] - .05, b=W[-1]["b"] + .35))
    assert i == len(words)
    for p, q in zip(L, L[1:]):
        p["b"] = min(p["b"], q["a"])
        if 0 < q["a"] - p["b"] < .25: p["b"] = q["a"]
    L[-1]["b"] = min(L[-1]["b"], FREEZE - .3)
    return L

if __name__ == "__main__":
    c = caps(); json.dump(c, open("caps.json", "w"), ensure_ascii=False)
    for x in c: print(round(x["a"], 2), round(x["b"], 2), " ".join(w["t"] for w in x["w"]))
