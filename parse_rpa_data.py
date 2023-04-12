import pandas as pd
import multiprocessing as mp
import glob
import requests
from bs4 import BeautifulSoup
import re
import time
import traceback
import random

FILTER_PHRASE = '품명에 제외 키워드 포함됨'

def check_if_process():
    path = 'C:\\Projects\\RPA_python\\cat_assigned.xlsx'
    filter_path = 'C:\\Projects\\RPA_python\\NaverCategoryAll.xlsx'
    df = pd.read_excel(path, header=0)
    df_cat_filter = pd.read_excel(filter_path, header=0, sheet_name='category')
    df_keyword_filter = pd.read_excel(filter_path, header=0, sheet_name='keywords')
    df = df.dropna(subset=['cat0'])
    df = df.fillna('')
    missing_filters = pd.DataFrame(columns=list(df.columns))
    for index, row in df.iterrows():
        item_name = str(row['품명'])
        filter_by_cat = df_cat_filter
        passer = 0
        for i in range(0, 4):
            cat_str = f'cat{i}'
            row_cat = str(row[cat_str]).strip()
            if len(row_cat) > 0:
                filter_by_cat = filter_by_cat[filter_by_cat[cat_str].str.strip() == row_cat]
        print(f'row:{row}')
        print(f'filter:{filter_by_cat}')
        if len(filter_by_cat) > 0:
            passer = int(filter_by_cat.iloc[0]['pass'])
        else:
            missing_filters.loc[len(missing_filters.index)] = row
        kw = ''
        if passer == 1:
            keywords = filter_by_cat.iloc[0]['keyword']
            if keywords != None:
                keywords = str(keywords).split(',')
                for keyword in keywords:
                    if keyword in item_name:
                        kw = keyword
                        passer = 0
                        break
        for idx, r in df_keyword_filter.iterrows():
            kwrd = str(r['keyword'])
            if kwrd in item_name:
                kw = kwrd
                passer = 0
                break
        df.loc[index, ['pass', 'keyword']] = [passer, kw]
    df.to_excel('eval.xlsx', index=False)
    missing_filters = missing_filters.loc[:, ['cat0', 'cat1', 'cat2', 'cat3']]
    missing_filters = missing_filters.drop_duplicates()
    missing_filters.to_excel('missing.xlsx', index=False)

    

def assign_cat():
    user_agent = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/110.0.0.0 Safari/537.36'
    headers = {'User-Agent': user_agent,
               'Access-Control-Allow-Origin': '*',
               'Access-Control-Allow-Methods': 'GET,POST,PUT,PATCH,DELETE,OPTIONS',
               'Access-Control-Allow-Headers': 'X-CSRF-Token, Content-Type'}
    df = pd.read_excel('unique_outputs.xlsx')
    row = df.loc[0]
    url = str(row['주문상품 URL'])
    item_name = str(row['품명'])
    req = requests.get(url, headers=headers)
    soup = BeautifulSoup(req.content, 'lxml')
    helmet = soup.find('script', {'data-react-helmet': 'true'})
    # print(helmet)
    regex = re.compile('"category":"(.*)","o')
    cat = re.findall(regex, str(helmet))
    
    for index, row in df.iterrows():
        url = str(row['주문상품 URL']).strip()
        item_name = str(row['품명']).strip()
        try:
            req = requests.get(url, headers=headers)
            soup = BeautifulSoup(req.content, 'lxml')
            helmet = soup.find('script', {'data-react-helmet': 'true'})
            cat = re.findall(regex, str(helmet))
            split_cat = cat[0].split('>')
            print(cat)
            for i in range(len(split_cat)):
                cat_str = f'cat{i}'
                df.loc[index, [cat_str]] = split_cat[i]
        except:
            print(traceback.format_exc())
        
        print(df.loc[index])
        time.sleep(random.randint(1,3))
    df.to_excel('cat_assigned.xlsx', index=False)


def run():
    path = 'C:\\Projects\\RPA_python\\rpa_dta'
    full_path = path + '\\*.xlsx'
    file_names = glob.glob(full_path)
    cpu_count = mp.cpu_count()
    step_size = round(len(file_names)/cpu_count)
    file_chunks = []
    procs = []
    res = []
    q = mp.Queue()
    full_file = pd.DataFrame()
    for i in range(0, len(file_names), step_size):
        chunk = file_names[i:i+step_size]
        file_chunks.append(chunk)
    for chunk in file_chunks:
        p = mp.Process(target=get_xlsx, args=(q, chunk))
        procs.append(p)
    for p in procs:
        p.start()
    for p in procs:
        r = q.get()
        res.append(r)
    for p in procs:
        p.join()
    for r in res:
        if len(full_file) == 0:
            full_file = pd.DataFrame(columns=list(r.columns))
        full_file = pd.concat([full_file, r], ignore_index=True)
    full_file.to_excel('output_all.xlsx', index=False)
    
def get_xlsx(q:mp.Queue, name_chunk:list) -> pd.DataFrame:
    sub_df = pd.DataFrame()
    for name in name_chunk:
        df_xlsx = pd.read_excel(name, sheet_name='Naver', header=0)
        if len(sub_df) == 0:
            sub_df = pd.DataFrame(columns=list(df_xlsx.columns))
        sub_df = pd.concat([sub_df, df_xlsx], ignore_index=True)
    q.put(sub_df)
    print(sub_df)

def extract_exceptions():
    path = 'output_all.xlsx'
    df_all = pd.read_excel(path)
    cpu_count = mp.cpu_count()
    step_size = round(len(df_all) / cpu_count)
    dta_chunks = []
    procs = []
    res = []
    filtered_df = pd.DataFrame()
    q = mp.Queue()
    for i in range(0, len(df_all), step_size):
        chunk = df_all[i:i+step_size]
        dta_chunks.append(chunk)
    for chunk in dta_chunks:
        p = mp.Process(target=filter_orders, args=(q, chunk))
        procs.append(p)
    for p in procs:
        p.start()
    for p in procs:
        r = q.get()
        res.append(r)
    for p in procs:
        p.join()
    for r in res:
        if len(filtered_df) == 0:
            filtered_df = pd.DataFrame(columns=list(r.columns))
        filtered_df = pd.concat([filtered_df, r], ignore_index=True)
    filtered_df.to_excel('filtered_output.xlsx', index=False)

def filter_orders(q:mp.Queue, chunk:pd.DataFrame) -> pd.DataFrame:
    sub_df = pd.DataFrame(columns=list(chunk.columns))
    for index, row in chunk.iterrows():
        fail = str(row['실패사유'])
        if FILTER_PHRASE in fail:
            sub_df.loc[len(sub_df.index)] = row
            print(row)
    
    q.put(sub_df)
    print(sub_df)
    


if __name__=="__main__":
    # extract_exceptions()
    # assign_cat()
    check_if_process()