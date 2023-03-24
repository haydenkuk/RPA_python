#!/usr/bin/env python
# -*- coding: utf-8 -*-

import os
import re
import sys
import json
import time
import requests
import pandas as pd
from bs4 import BeautifulSoup
from multiprocessing import Queue, Process
import multiprocessing as mp
import traceback


def godomall_url(url):
	session = requests.Session()

	file_exists = os.path.exists('godomall_credentials.json')
	if file_exists:
		with open('godomall_credentials.json', 'r') as json_input:
			cookies = json.load(json_input)
			session.cookies.update(cookies)

	retry_count = 0
	check_flag = False
	while True:

		if retry_count > 3:
			return '<01>'

		try:
			response = session.get(url)

			if 'location.replace(\'../login/login.php\')' in response.text:

				form_data = {'returnUrl': '', 'close': '', 'm_id': 'kevin@bringko.com', 'password': 'Vita.brevi5b', 'save_login_status': 'y'}
				response = session.post('https://bringko.com/shop/member/login_ok.php', data=form_data)

				with open('godomall_credentials.json', 'w') as json_output:
					json.dump(session.cookies.get_dict(), json_output)
			else:
				return response

		except:
			time.sleep(10)

		retry_count += 1

def test_row(order_num, product_no, scope):
	url = 'https://bringko.com/shop/admin/order/bringko_order_view.php?type=edit_val_adm&BCode={}&Gsno1=2'.format(order_num)
	response = godomall_url(url)
	soup = BeautifulSoup(response.content, 'html.parser')
	allow_rpa = False
	prdt_memo = soup.find_all('td', string='상품 메모')[product_no-1].parent.find_all('td')[1].text.strip()
	admin_memo = soup.find_all('td', string='관리자 메모')[product_no].parent.find_all('td')[1].text.strip()

	prdt_memo_check = False
	if len(prdt_memo) > 0:
		prdt_memo_check = True

	admin_memo_check = False
	if len(admin_memo) > 0:
		admin_memo_check = True
		print(f'admin_memo:{admin_memo}')
		if 'last' in scope.lower():
			admin_memo = admin_memo.split('\n')[-1].strip()
		elif 'first' in scope.lower():
			admin_memo = admin_memo.split('\n')[0].strip()

	if 'ALLOW_RPA' in admin_memo:
		allow_rpa = True
		print(admin_memo)

	print(f'pfdt_memo_check:{prdt_memo_check}')
	print(f'admin_memo_check:{admin_memo_check}')
	print(f'admin_memo:{admin_memo}')
	print(f'allow_rpa:{allow_rpa}')

def multi_main_proc(mall, filepath, order_type, event_keyword, scope):
	list_new_cols = ['상품 메모', '관리자 메모', str(event_keyword), 'ALLOW_RPA']
	html_cache = {}
	cpu_count = mp.cpu_count()
	if order_type.lower() == 'normal':
		df = pd.read_html(godomall_url('https://bringko.com/shop/admin/order/bringko_excel_ord.php?site={}&date_src=&promo_chk=N'.format(mall.lower())).content, header=0)[-1]
		df['구분'] = '일반'
	else:
		df = pd.read_html(godomall_url('https://bringko.com/shop/admin/order/bringko_excel_ord.php?site={}&date_src=&promo_chk=Y'.format(mall.lower())).content, header=0)[-1]
		df['구분'] = '이벤트'
	# df = pd.concat([df1, df2]).reset_index(drop=True)
	for new_col in list_new_cols:
		df[new_col] = ''
	df_len = len(df)
	step_size = round(df_len/cpu_count)
	dfs = []
	procs = []
	res = []
	output_df = pd.DataFrame(columns=list(df.columns))
	for i in range(0, df_len, step_size):
		sub_df = df[i:i+step_size]
		dfs.append(sub_df)
	q = Queue()
	for i in range(0, len(dfs)):
		sub_df = dfs[i]
		p = Process(target=proc_order_data, args=(q, sub_df, html_cache, event_keyword, scope))
		procs.append(p)
	for p in procs:
		p.start()
	for p in procs:
		r = q.get()
		res.append(r)
	for p in procs:
		p.join()
	for r in res:
		print(r)
		output_df = pd.concat([output_df, r], ignore_index=True)
	output_df.sort_values(by=['주문번호'])

	filename = os.path.basename(filepath)
	sheetname = filename.split('.')[0]

	output_df.to_excel(filepath, sheet_name=sheetname, index=False)

	return '<00>'
	
	

def proc_order_data(queue:Queue, df:pd.DataFrame, html_cache, event_keyword, scope):
	for index, row in df.iterrows():
		order_id = row['주문번호']
		product_no = row['주문번호 Sub']
		response = None
		if order_id in html_cache.keys():
			response = html_cache[order_id]
		else:
			url = 'https://bringko.com/shop/admin/order/bringko_order_view.php?type=edit_val_adm&BCode={}&Gsno1=2'.format(order_id)
			response = godomall_url(url)
			html_cache[order_id] = response

		soup = BeautifulSoup(response.content, 'html.parser')

		allow_rpa = False
		prdt_memo = soup.find_all('td', string='상품 메모')[product_no-1].parent.find_all('td')[1].text.strip()
		admin_memo = soup.find_all('td', string='관리자 메모')[product_no].parent.find_all('td')[1].text.strip()

		prdt_memo_check = False
		if len(prdt_memo) > 0:
			prdt_memo_check = True
			df.loc()[index, '상품 메모'] = 'O'

		admin_memo_check = False
		event_memo_check = False
		if len(admin_memo) > 0:
			admin_memo_check = True
			df.loc()[index, '관리자 메모'] = 'O'
			if 'last' in scope.lower():
				admin_memo = admin_memo.split('\n')[-1].strip()
			elif 'first' in scope.lower():
				admin_memo = admin_memo.split('\n')[0].strip()

		if len(event_keyword.strip()) > 0:
			if event_keyword in admin_memo:
				event_memo_check = True
				df.loc()[index, event_keyword] = 'O'
				print(admin_memo)

		if 'ALLOW_RPA' in admin_memo:
			allow_rpa = True
			df.loc()[index, 'ALLOW_RPA'] = 'O'

		if allow_rpa is True:
			df.loc()[index, '메모유무'] = ''
		elif event_memo_check is True:
			df.loc()[index, '메모유무'] = ''
		elif admin_memo_check is True or prdt_memo_check is True:
			df.loc()[index, '메모유무'] = 'Y'

		print(row)
	queue.put(df)


def main_proc(mall, filepath, event_keyword, scope):

	# GET ORDER EXCEL
	df1 = pd.read_html(godomall_url('https://bringko.com/shop/admin/order/bringko_excel_ord.php?site={}&date_src=&promo_chk=N'.format(mall.lower())).content, header=0)[-1]
	df1['구분'] = '일반'
	df2 = pd.read_html(godomall_url('https://bringko.com/shop/admin/order/bringko_excel_ord.php?site={}&date_src=&promo_chk=Y'.format(mall.lower())).content, header=0)[-1]
	df2['구분'] = '이벤트'
	df = pd.concat([df1, df2]).reset_index(drop=True)
	
	df['상품 메모'] = ''
	df['관리자 메모'] = ''
	df[event_keyword] = ''
	df['ALLOW_RPA'] = ''

	html_cache = {}

	for index, row in df.iterrows():
		order_id = row['주문번호']
		product_no = row['주문번호 Sub']
		response = None
		if order_id in html_cache.keys():
			response = html_cache[order_id]
		else:
			url = 'https://bringko.com/shop/admin/order/bringko_order_view.php?type=edit_val_adm&BCode={}&Gsno1=2'.format(order_id)
			response = godomall_url(url)
			html_cache[order_id] = response

		soup = BeautifulSoup(response.content, 'html.parser')

		allow_rpa = False
		prdt_memo = soup.find_all('td', string='상품 메모')[product_no-1].parent.find_all('td')[1].text.strip()
		admin_memo = soup.find_all('td', string='관리자 메모')[product_no].parent.find_all('td')[1].text.strip()

		prdt_memo_check = False
		if len(prdt_memo) > 0:
			prdt_memo_check = True
			df.loc()[index, '상품 메모'] = 'O'

		admin_memo_check = False
		if len(admin_memo) > 0:
			admin_memo_check = True
			df.loc()[index, '관리자 메모'] = 'O'
			print(f'admin_memo:{admin_memo}')
			if 'last' in scope.lower():
				admin_memo = admin_memo.split('\n')[-1].strip()
			elif 'first' in scope.lower():
				admin_memo = admin_memo.split('\n')[0].strip()

		if len(event_keyword.strip()) > 0:
			if event_keyword in admin_memo:
				admin_memo_check = False
				df.loc()[index, event_keyword] = 'O'

		if 'ALLOW_RPA' in admin_memo:
			allow_rpa = True
			df.loc()[index, 'ALLOW_RPA'] = 'O'
			print(admin_memo)

		if allow_rpa is True:
			df.loc()[index, '메모유무'] = ''
		else:
			if admin_memo_check is True or prdt_memo_check is True:
				df.loc()[index, '메모유무'] = 'Y'
		print(row)

	# Save Order DataFrame to Excel
	filename = os.path.basename(filepath)
	sheetname = filename.split('.')[0]

	df.to_excel(filepath, sheet_name=sheetname, index=False)

	return '<00>'


if __name__ == '__main__':

	# test_row('1679389981391', 2, 'LAST')
	try:
		result = multi_main_proc(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5])
		print(result)
	except Exception as e:
		print(e)
		print(traceback.format_exc())
		print('<02>')