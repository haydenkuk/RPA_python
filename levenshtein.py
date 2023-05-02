from fuzzywuzzy import fuzz
import sys
import re

def compare(input1:str, input2:str):
    # print(f'before:{input1}/{input2}')
    input1 = sanitize_text(input1)
    input2 = sanitize_text(input2)
    # print(f'after:{input1}/{input2}')
    token_ratio = fuzz.token_set_ratio(input1, input2)
    normal_ratio = fuzz.ratio(input1, input2)
    ratio = (token_ratio + normal_ratio)/2
    # print(f'{token_ratio}/{normal_ratio}/{ratio}/{input1}/{input2}')

    return ratio


def sanitize_text(text):
    text = re.sub(r'\s\([0-9]+원\)', '', text)
    text = re.sub(r'\s\(\+[0-9]+원\)', '', text)  # 괄호 및 내용 제거
    text = text.lower()  # 알파벳 소문자로 변환
    text = text.strip()  # 텍스트 양옆 스페이스 제거

    return text

if __name__ == "__main__":
    if len(sys.argv) == 3:
        print(compare(sys.argv[1], sys.argv[2]))
    else:
        print('100')