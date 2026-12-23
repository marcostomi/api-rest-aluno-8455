import json, time, uuid, random, queue
from datetime import datetime, timezone

DEVICE_ID = "sensor-8455"
MAX_RETRIES = 2

def agora():
    return datetime.now(timezone.utc).isoformat()

def log(etapa, msg):
    print(f"{agora()} [{etapa}] {msg}", flush=True)

def gerar_evento():
    return {
        "event_id": str(uuid.uuid4()),
        "device_id": DEVICE_ID,
        "timestamp": agora(),
        "temperatura_c": round(random.uniform(18.0, 42.0), 2),
        "umidade_pct": round(random.uniform(30.0, 85.0), 1),
    }

# ---------- INGESTAO (simulador -> fila) ----------
fila = queue.Queue()
eventos = []
for _ in range(5):
    eventos.append(gerar_evento())
    time.sleep(0.5)

duplicado = dict(eventos[1])  # mesmo event_id (reentrega proposital)
invalido = {"event_id": str(uuid.uuid4()), "device_id": DEVICE_ID,
            "timestamp": agora(), "temperatura_c": "ERRO_SENSOR", "umidade_pct": 150}

fluxo = eventos[:2] + [duplicado] + eventos[2:4] + [invalido] + eventos[4:]
for ev in fluxo:
    fila.put(json.dumps(ev))
    log("INGESTAO", f"publicado event_id={ev['event_id']} payload={json.dumps(ev)}")
log("INGESTAO", f"total publicado na fila: {fila.qsize()} mensagens")

# ---------- PROCESSAMENTO (consumidor idempotente) ----------
def validar(ev):
    if ev.get("device_id") != DEVICE_ID:
        return "device_id invalido"
    t, u = ev.get("temperatura_c"), ev.get("umidade_pct")
    if not isinstance(t, (int, float)) or not -40 <= t <= 85:
        return f"temperatura_c invalida ({t})"
    if not isinstance(u, (int, float)) or not 0 <= u <= 100:
        return f"umidade_pct fora da faixa ({u})"
    return None

processados, banco, dlq = set(), [], []
duplicados = 0
while not fila.empty():
    msg = fila.get()
    ev = json.loads(msg)
    eid = ev["event_id"]
    if eid in processados:
        duplicados += 1
        log("PROCESSAMENTO", f"DUPLICADO ignorado event_id={eid} -> ACK (contagem inalterada)")
        continue
    for tentativa in range(1, MAX_RETRIES + 1):
        erro = validar(ev)
        if erro is None:
            break
        log("PROCESSAMENTO", f"FALHA tentativa {tentativa}/{MAX_RETRIES} event_id={eid}: {erro} -> NACK")
    if erro:
        dlq.append({"event_id": eid, "motivo": erro, "payload": ev})
        log("DLQ", f"event_id={eid} isolado na Dead-Letter Queue")
        continue
    banco.append(ev)
    processados.add(eid)
    log("PROCESSAMENTO", f"OK event_id={eid} temp={ev['temperatura_c']} umid={ev['umidade_pct']} -> ACK")

temps = [e["temperatura_c"] for e in banco]
umids = [e["umidade_pct"] for e in banco]
resumo = {
    "aluno": "aluno-8455",
    "device_id": DEVICE_ID,
    "mensagens_recebidas": len(fluxo),
    "eventos_processados_unicos": len(banco),
    "duplicados_ignorados": duplicados,
    "enviados_dlq": len(dlq),
    "temperatura_media_c": round(sum(temps) / len(temps), 2),
    "temperatura_max_c": max(temps),
    "umidade_media_pct": round(sum(umids) / len(umids), 1),
    "alertas_temp_acima_38c": sum(1 for t in temps if t > 38.0),
    "dlq": [{"event_id": d["event_id"], "motivo": d["motivo"]} for d in dlq],
    "gerado_em": agora(),
}
with open("resumo_8455.json", "w") as f:
    json.dump(resumo, f, indent=2, ensure_ascii=False)
log("RESUMO", json.dumps(resumo, ensure_ascii=False))
