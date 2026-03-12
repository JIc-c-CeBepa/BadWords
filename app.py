import json
from datetime import datetime

import numpy as np
import pandas as pd
import streamlit as st
import tensorflow as tf
import pymysql
from transformers import pipeline



KERAS_MODEL_PATH = "toxicity_3labels.keras"
KERAS_LABELS_PATH = "toxicity_labels.json"
HF_MODEL_NAME = "s-nlp/russian_toxicity_classifier"

DEFAULT_THRESHOLD = 0.5



def get_db_conn():
    cfg = st.secrets["mysql"]
    return pymysql.connect(
        host=cfg["host"],
        port=int(cfg.get("port", 3306)),
        user=cfg["user"],
        password=cfg["password"],
        database=cfg["database"],
        charset=cfg.get("charset", "utf8mb4"),
        cursorclass=pymysql.cursors.DictCursor,
        autocommit=True,
    )





def insert_comment(
    comment_text: str,
    threshold: float,
    keras_scores: dict,
    keras_is_toxic: bool,
    hf_label: str,
    hf_score: float,
    hf_is_toxic: bool,
):
    conn = get_db_conn()
    with conn.cursor() as cur:
        cur.execute(
            """
            INSERT INTO comments (
                created_at, comment_text,
                keras_threshold, keras_insult, keras_threat, keras_obscenity, keras_is_toxic,
                hf_label, hf_score, hf_is_toxic
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (
                datetime.now(),
                comment_text,
                float(threshold),
                float(keras_scores.get("insult", 0.0)),
                float(keras_scores.get("threat", 0.0)),
                float(keras_scores.get("obscenity", 0.0)),
                int(bool(keras_is_toxic)),
                str(hf_label),
                float(hf_score),
                int(bool(hf_is_toxic)),
            ),
        )
    conn.close()


def fetch_comments(limit: int = 200):
    conn = get_db_conn()
    with conn.cursor() as cur:
        cur.execute(
            """
            SELECT *
            FROM comments
            ORDER BY id DESC
            LIMIT %s
            """,
            (int(limit),),
        )
        rows = cur.fetchall()
    conn.close()
    return rows



@st.cache_resource
def load_keras_model_and_labels():
    model = tf.keras.models.load_model(KERAS_MODEL_PATH)
    with open(KERAS_LABELS_PATH, "r", encoding="utf-8") as f:
        labels = json.load(f)


    return model, labels


@st.cache_resource
def load_hf_pipeline():

    clf = pipeline(
        "text-classification",
        model=HF_MODEL_NAME,
        tokenizer=HF_MODEL_NAME,
        top_k=None,
    )
    return clf



def predict_keras(model, labels, text: str, threshold: float):

    x = tf.constant([[text]], dtype=tf.string)

    probs = model.predict(x, verbose=0)[0]
    scores = {lab: float(p) for lab, p in zip(labels, probs)}

    is_toxic = any(v >= threshold for v in scores.values())
    toxic_labels = [k for k, v in scores.items() if v >= threshold]
    return scores, is_toxic, toxic_labels


def predict_hf(clf, text: str):
    out = clf(text)


    if isinstance(out, list) and len(out) == 1 and isinstance(out[0], list):

        best = max(out[0], key=lambda x: x["score"])
    elif isinstance(out, list) and len(out) > 0 and isinstance(out[0], dict):
        best = out[0]
    else:

        best = {"label": "UNKNOWN", "score": 0.0}

    label = str(best.get("label", "UNKNOWN"))
    score = float(best.get("score", 0.0))


    label_lower = label.lower()
    hf_is_toxic = ("toxic" in label_lower) or (label_lower in {"label_1", "1", "toxic"})
    return label, score, hf_is_toxic



st.set_page_config(page_title="Toxicity Checker", layout="wide")

st.title(" Проверка токсичности комментариев ")

with st.sidebar:
    st.header("Навигация")
    page = st.radio("Выбор раздела:", ["Проверка комментария", "История"])

try:
    keras_model, keras_labels = load_keras_model_and_labels()
except Exception as e:
    st.error("Не удалось загрузить твою Keras модель / labels.")
    st.exception(e)
    st.stop()

try:
    hf_clf = load_hf_pipeline()
except Exception as e:
    st.error("Не удалось загрузить HuggingFace модель s-nlp/russian_toxicity_classifier.")
    st.exception(e)
    st.stop()


if page == "Проверка комментария":
    st.subheader("Напишите комментарий")

    text = st.text_area("Комментарий", height=140, placeholder="Введите текст")

    colA, colB = st.columns([1, 1])


    if st.button("Проверить", type="primary", disabled=(not text.strip())):
        text_str = text.strip()


        keras_scores, keras_is_toxic, keras_toxic_labels = predict_keras(
            keras_model, keras_labels, text_str, DEFAULT_THRESHOLD
        )
        hf_label, hf_score, hf_is_toxic = predict_hf(hf_clf, text_str)


        c1, c2 = st.columns(2)

        with c1:
            st.markdown("###  Keras")
            st.write(f"**Порог:** {DEFAULT_THRESHOLD:.2f}")
            st.write("**Токсичный:**", " Да" if keras_is_toxic else " Нет")
            st.write("**Метки (>= порога):**", ", ".join(keras_toxic_labels) if keras_toxic_labels else "— (нормальный)")

            # table scores
            df_scores = pd.DataFrame(
                [{"label": k, "score": v} for k, v in keras_scores.items()]
            ).sort_values("score", ascending=False)
            st.dataframe(df_scores, use_container_width=True, hide_index=True)

        with c2:
            st.markdown("### russian_toxicity_classifier")
            st.write("**Label:**", hf_label)
            st.write("**Score:**", f"{hf_score:.4f}")
            st.write("**Токсичный :**", " Да" if hf_is_toxic else " Нет")




        try:
            insert_comment(
                comment_text=text_str,
                threshold=DEFAULT_THRESHOLD,
                keras_scores=keras_scores,
                keras_is_toxic=keras_is_toxic,
                hf_label=hf_label,
                hf_score=hf_score,
                hf_is_toxic=hf_is_toxic,
            )
            st.success("Сохранено в БД ")
        except Exception as e:
            st.error("Не удалось сохранить в БД")
            st.exception(e)

elif page == "История":
    st.subheader("История комментариев")

    col1, col2, col3 = st.columns([1, 1, 2])
    with col1:
        refresh = st.button("Обновить")



    try:
        rows = fetch_comments()
        df_hist = pd.DataFrame(rows)

        if df_hist.empty:
            st.info("Пока нет записей в БД.")
        else:




            df_view = df_hist[
                [
                    "id", "created_at", "comment_text",
                    "keras_threshold", "keras_is_toxic",
                    "keras_insult", "keras_threat", "keras_obscenity",
                    "hf_label", "hf_score", "hf_is_toxic"
                ]
            ].copy()

            st.dataframe(
                df_view,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "comment_text": st.column_config.TextColumn("comment_text", width="large"),
                }
            )

    except Exception as e:
        st.error("Ошибка чтения из MySQL.")
        st.exception(e)