#-*- coding:utf-8 -*-
import re

def calc(formulas:str) -> tuple[int|None,Exception|None]:
    if not formulas:
        return None, None
    patterns = [
        (r"(\d+)\s*\*\s*(\d+)\s*=\s*\?", "*"),
        (r"(\d+)\s*x\s*(\d+)\s*=\s*\?", "*"),
        (r"(\d+)\s*×\s*(\d+)\s*=\s*\?", "*"),
        (r"(\d+)\s*\+\s*(\d+)\s*=\s*\?", "+"),
        (r"(\d+)\s*\-\s*(\d+)\s*=\s*\?", "-"),
        (r"(\d+)\s*÷\s*(\d+)\s*=\s*\?", "/"),
        (r"(\d+)\s*/\s*(\d+)\s*=\s*\?", "/"),
    ]
    for pattern, operator in patterns:
        match = re.search(pattern, formulas, re.IGNORECASE)
        if match:
            num1 = int(match.group(1))
            num2 = int(match.group(2))
            res = 0
            if operator == "*":
                res = num1 * num2
            elif operator == "+":
                res = num1 + num2
            elif operator == "-":
                res = num1 - num2
            elif operator == "/":
                if num2 == 0:
                    return None, Exception("除数不能为0")
                res = num1 / num2
            return int(res), None

    return None,Exception("无法识别公式")