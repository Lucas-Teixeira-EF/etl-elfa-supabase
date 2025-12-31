# nome do arquivo: transform.py
from datetime import datetime

def format_date(date_str):
    if date_str:
        try:
            return datetime.fromisoformat(date_str.replace('Z', '+00:00'))
        except (ValueError, TypeError):
            return None
    return None

def safe_get(data, keys):
    if not data: return None
    current = data
    for key in keys:
        if isinstance(current, dict):
            current = current.get(key)
        elif isinstance(current, list) and key in (0, '0'):
            try: current = current[0]
            except (IndexError, TypeError): return None
        else: return None
        if current is None: return None
    return current

def extract_desafio(idea):
    challenge = safe_get(idea, ['challenge'])
    if not challenge: return None
    return (
        safe_get(challenge, ['_id']), safe_get(challenge, ['name']),
        safe_get(challenge, ['description']), safe_get(challenge, ['goal']),
        format_date(safe_get(challenge, ['startDate'])), format_date(safe_get(challenge, ['dueDate'])),
        format_date(safe_get(challenge, ['resultDate'])), safe_get(challenge, ['statusChallenge', 'name']),
        safe_get(challenge, ['banner', 'url']), format_date(safe_get(challenge, ['createdAt']))
    )

def extract_ideia(idea):
    bu_local = safe_get(idea, ['businessUnitLocal', 0])
    return (
        safe_get(idea, ['_id']), safe_get(idea, ['code']), safe_get(idea, ['name']),
        safe_get(idea, ['problem']), safe_get(idea, ['solution']), safe_get(idea, ['challenge', '_id']),
        safe_get(idea, ['userName']), safe_get(idea, ['userEmail']),
        safe_get(bu_local, ['businessUnit', 'name']), safe_get(bu_local, ['occupationArea', 'name']),
        safe_get(bu_local, ['local', 'name']), safe_get(idea, ['currentStepFlux', 'ideaStepFlux', 'name']),
        format_date(safe_get(idea, ['currentStepFlux', 'createdAt'])), safe_get(idea, ['evaluatorName']),
        safe_get(idea, ['evaluatorEmail']), safe_get(idea, ['estimatedExecutionCost']),
        safe_get(idea, ['estimatedFinancialReturn']), safe_get(idea, ['custoEstimado']),
        safe_get(idea, ['custoReal']), safe_get(idea, ['retornoEstimado']),
        safe_get(idea, ['retornoReal']), format_date(safe_get(idea, ['createdAt']))
    )

def extract_historico(idea):
    history = safe_get(idea, ['evaluationStepsHistory'])
    idea_id = safe_get(idea, ['_id'])
    records = []
    if not history or not idea_id: return records
    for item in history:
        avaliador_nome = safe_get(item, ['evaluator', 'name']) or safe_get(idea, ['evaluatorName'])
        records.append((
            idea_id, avaliador_nome, safe_get(item, ['decision', 'title']),
            safe_get(item, ['observation']), format_date(safe_get(item, ['evaluatedAt'])),
            safe_get(item, ['stepEvaluated']), format_date(safe_get(item, ['createdAt']))
        ))
    return records