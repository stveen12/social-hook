import psycopg2
import json
from pathlib import Path
import uuid
import os
import json
from datetime import datetime
import logging
import sys

DB_CONFIG = {
    'host': '10.22.65.156',
    'port': 5432,
    'user': 'prk',
    'password': 'prk',
    'dbname': 'rig',
}

logging.basicConfig(level=logging.DEBUG)

def get_connection():
    return psycopg2.connect(**DB_CONFIG)

def create_header_record(svc_type, username, data_obj, trainee_id=None, status=0):
    """Create a headersocialmediascraper record and return the id."""
    rec_id = str(uuid.uuid4())
    with get_connection() as conn:
        print(trainee_id)
        with conn.cursor() as cur:
            cur.execute('''
                INSERT INTO headersocialmediascraper (id, type, username, data, status, ishardskill, setiment, response, "traineeId")
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            ''', (
                rec_id,
                svc_type,
                username,
                json.dumps(data_obj) if data_obj is not None else None,
                status,
                None,
                None,
                None,
                trainee_id,
            ))
        conn.commit()
    return rec_id


def update_header_record(rec_id, data_obj=None, status=None, response=None):
    """Update record by id. Only provided fields will be updated."""
    sets = []
    params = []
    if data_obj is not None:
        sets.append("data = %s")
        params.append(json.dumps(data_obj))
    if status is not None:
        sets.append("status = %s")
        params.append(status)
    if response is not None:
        sets.append("response = %s")
        params.append(response)

    if not sets:
        return

    sql = f"UPDATE headersocialmediascraper SET {', '.join(sets)} WHERE id = %s"
    params.append(rec_id)
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(sql, params)
        conn.commit()

def insert_header_social_media(data_obj, media_type, username, trainee_id):
    logging.debug("===========")
    logging.debug(username)
    logging.debug(trainee_id)
    logging.debug(data_obj)
    logging.debug("===========")
    
    try:
        conn = psycopg2.connect(
            host=DB_CONFIG["host"],
            port=DB_CONFIG["port"],
            user=DB_CONFIG["user"],
            password=DB_CONFIG["password"],
            dbname=DB_CONFIG["dbname"]
        )

        cursor = conn.cursor()

        # print(data_obj['posts'])
        # print(type(data_obj))
        logging.debug(media_type)
        rec_id = str(uuid.uuid4())
        
        if media_type != 'github':
            if data_obj[0]['posts'] != None:
                logging.debug("Masuk selain github")
                for post in data_obj[0]['posts']:
                    new_data = {"post":  post}
                    print(new_data)
                    cursor.execute('''
                        INSERT INTO headersocialmediascraper (id, type, username, data,responsehardskill,responsesoftskill, "traineeId")
                        VALUES (%s, %s, %s, %s, %s, %s, %s)
                    ''', (
                        rec_id,
                        media_type,
                        json.dumps(username) if isinstance(username, list) else username,
                        json.dumps(new_data) if new_data is not None else None,
                        "Response_AI Hardskill",
                        "Response_AI Softskill",
                        trainee_id,
                    ))
                    conn.commit()
        else:
            logging.debug(media_type)
            logging.debug(data_obj)          
            cursor.execute('''
               INSERT INTO headersocialmediascraper (id, type, username, data, responsehardskill,responsesoftskill, "traineeId")
                        VALUES (%s, %s, %s, %s, %s, %s, %s)
            ''', (
               rec_id,
                media_type,
                json.dumps(username) if isinstance(username, list) else username,
                json.dumps(data_obj),
                "Response_AI Hardskill",
                "Response_AI Softskill",
                trainee_id,
            ))
            conn.commit()
            logging.debug("harus nya ke save kok")
        print("Insert OK:")

        cursor.close()
        conn.close()
    except Exception as e:
        print("DB Insert Error:", e)



def insert_combined_json(json_path_or_obj, trainee_id=None):
    """
    Insert combined results (from combined_results.json or dict) into headersocialmediascraper.
    If a header row exists (matching type + username + trainee_id) it will be updated (status=1 + data),
    otherwise a new header row will be created with status=1.
    """
    if isinstance(json_path_or_obj, (str, Path)):
        with open(json_path_or_obj, encoding='utf-8') as f:
            data = json.load(f)
    else:
        data = json_path_or_obj

    def _find_header_id(cur, svc_type, username, trainee_id_val):
        # Match traineeId including NULL via IS NOT DISTINCT FROM
        cur.execute(
            '''SELECT id FROM headersocialmediascraper WHERE type = %s AND username = %s AND "traineeId" IS NOT DISTINCT FROM %s ORDER BY createdate DESC LIMIT 1''',
            (svc_type, username, trainee_id_val),
        )
        r = cur.fetchone()
        return r[0] if r else None

    with get_connection() as conn:
        with conn.cursor() as cur:
            # GitHub
            for user in data.get('github', []):
                login = user.get('login')
                if not login:
                    continue
                hid = _find_header_id(cur, 'github', login, trainee_id)
                if hid:
                    update_header_record(hid, data_obj=user, status=1)
                else:
                    create_header_record('github', login, user, trainee_id=trainee_id, status=1)

            # Instagram
            for user in data.get('instagram', []):
                uname = user.get('username')
                if not uname:
                    continue
                hid = _find_header_id(cur, 'instagram', uname, trainee_id)
                if hid:
                    update_header_record(hid, data_obj=user, status=1)
                else:
                    create_header_record('instagram', uname, user, trainee_id=trainee_id, status=1)

            # X/Twitter
            for user in data.get('xtwitter', []):
                uname = user.get('username')
                if not uname:
                    continue
                hid = _find_header_id(cur, 'xtwitter', uname, trainee_id)
                if hid:
                    update_header_record(hid, data_obj=user, status=1)
                else:
                    create_header_record('xtwitter', uname, user, trainee_id=trainee_id, status=1)

        conn.commit()