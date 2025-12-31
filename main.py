import psycopg2
import os
from datetime import datetime, timedelta

def get_connection():
    return psycopg2.connect(
        host=os.environ['DB_HOST'],
        database=os.environ['DB_NAME'],
        user=os.environ['DB_USER'],
        password=os.environ['DB_PASS'],
        port=os.environ['DB_PORT'],
        sslmode='require'
    )

def get_last_date():
    try:
        conn = get_connection()
        cur = conn.cursor()
        # Pega a data mais recente salva no banco
        cur.execute("SELECT MAX(data_criacao) FROM ideias;")
        res = cur.fetchone()[0]
        conn.close()
        
        if res: 
            # Retorna a data do banco para pegar só o que é novo
            return res.date().strftime('%Y-%m-%d')
            
        # Se o banco estiver vazio (fallback)
        return (datetime.now() - timedelta(days=365)).strftime('%Y-%m-%d')

    except Exception as e:
        print(f"Aviso data: {e}. Usando data padrão.")
        return (datetime.now() - timedelta(days=365)).strftime('%Y-%m-%d')

def load_data(desafios, ideias, historico):
    if not desafios and not ideias and not historico:
        return

    conn = get_connection()
    cur = conn.cursor()
    
    try:
        if desafios:
            cols_d = "id_desafio, nome, descricao, meta, data_inicio, data_fim, data_resultado, status_desafio, url_banner, data_criacao_api"
            q_d = f"INSERT INTO desafios ({cols_d}) VALUES ({', '.join(['%s']*10)}) ON CONFLICT (id_desafio) DO UPDATE SET nome=EXCLUDED.nome, status_desafio=EXCLUDED.status_desafio"
            cur.executemany(q_d, desafios)

        if ideias:
            # Atenção: tabela 'ideias' em português
            cols_i = "id_ideia, codigo, titulo, descricao_problema, solucao_proposta, fk_desafio, idealizador_nome, idealizador_email, unidade_negocio, area_ocupacao, localidade, etapa_atual, data_etapa, avaliador_nome_atual, avaliador_email_atual, custo_estimado_inicial, retorno_estimado_inicial, custo_estimado, custo_real, retorno_estimado, retorno_real, data_criacao"
            q_i = f"INSERT INTO ideias ({cols_i}) VALUES ({', '.join(['%s']*22)}) ON CONFLICT (id_ideia) DO UPDATE SET titulo=EXCLUDED.titulo, etapa_atual=EXCLUDED.etapa_atual"
            cur.executemany(q_i, ideias)

        if historico:
            cols_h = "fk_ideia, avaliador_nome, decisao, observacao, data_avaliacao, step_id_avaliado, data_registro_api"
            q_h = f"INSERT INTO historico_avaliacoes ({cols_h}) VALUES ({', '.join(['%s']*7)})"
            cur.executemany(q_h, historico)

        conn.commit()
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()