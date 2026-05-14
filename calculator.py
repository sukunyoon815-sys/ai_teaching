import math
import tkinter as tk
from tkinter import messagebox


class ScientificCalculator(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("공학용 계산기")
        self.geometry("520x680")
        self.minsize(390, 560)
        self.configure(bg="#101417")

        self.expression = ""
        self.memory = 0.0
        self.angle_mode = tk.StringVar(value="DEG")
        self.just_evaluated = False

        self._build_ui()
        self._bind_keys()
        self._update_display(preview=False)

    def _build_ui(self):
        self.columnconfigure(0, weight=1)
        self.rowconfigure(2, weight=1)

        display = tk.Frame(self, bg="#182026", padx=18, pady=16)
        display.grid(row=0, column=0, sticky="nsew")
        display.columnconfigure(0, weight=1)

        self.status_label = tk.Label(
            display,
            bg="#182026",
            fg="#98abb2",
            anchor="w",
            font=("Arial", 11),
        )
        self.status_label.grid(row=0, column=0, sticky="ew")

        self.expression_label = tk.Label(
            display,
            bg="#182026",
            fg="#b7c8ce",
            anchor="e",
            font=("Arial", 18),
            wraplength=460,
            justify="right",
        )
        self.expression_label.grid(row=1, column=0, sticky="ew", pady=(14, 2))

        self.result_label = tk.Label(
            display,
            bg="#182026",
            fg="#edf4f5",
            anchor="e",
            font=("Arial", 34, "bold"),
            wraplength=460,
            justify="right",
        )
        self.result_label.grid(row=2, column=0, sticky="ew")

        modes = tk.Frame(self, bg="#182026", padx=10, pady=10)
        modes.grid(row=1, column=0, sticky="ew")
        for col in range(4):
            modes.columnconfigure(col, weight=1, uniform="mode")

        self.deg_button = self._button(modes, "DEG", lambda: self._set_angle_mode("DEG"), style="mode")
        self.rad_button = self._button(modes, "RAD", lambda: self._set_angle_mode("RAD"), style="mode")
        self.copy_button = self._button(modes, "COPY", self._copy_result, style="mode")
        self.back_button = self._button(modes, "⌫", self._backspace, style="mode")

        self.deg_button.grid(row=0, column=0, sticky="nsew", padx=4, pady=4)
        self.rad_button.grid(row=0, column=1, sticky="nsew", padx=4, pady=4)
        self.copy_button.grid(row=0, column=2, sticky="nsew", padx=4, pady=4)
        self.back_button.grid(row=0, column=3, sticky="nsew", padx=4, pady=4)

        keys = tk.Frame(self, bg="#182026", padx=10, pady=10)
        keys.grid(row=2, column=0, sticky="nsew")
        for row in range(7):
            keys.rowconfigure(row, weight=1, uniform="key")
        for col in range(6):
            keys.columnconfigure(col, weight=1, uniform="key")

        layout = [
            [("AC", self._clear_all, "danger"), ("CE", self._clear_entry, "key"),
             ("MC", lambda: self._memory("clear"), "key"), ("MR", lambda: self._memory("recall"), "key"),
             ("M+", lambda: self._memory("add"), "key"), ("M-", lambda: self._memory("subtract"), "key")],
            [("sin", lambda: self._append("sin("), "fn"), ("cos", lambda: self._append("cos("), "fn"),
             ("tan", lambda: self._append("tan("), "fn"), ("sin⁻¹", lambda: self._append("asin("), "fn"),
             ("cos⁻¹", lambda: self._append("acos("), "fn"), ("tan⁻¹", lambda: self._append("atan("), "fn")],
            [("log", lambda: self._append("log("), "fn"), ("ln", lambda: self._append("ln("), "fn"),
             ("√", lambda: self._append("sqrt("), "fn"), ("abs", lambda: self._append("abs("), "fn"),
             ("n!", lambda: self._append("!"), "fn"), ("xʸ", lambda: self._append("^"), "op")],
            [("7", lambda: self._append("7"), "key"), ("8", lambda: self._append("8"), "key"),
             ("9", lambda: self._append("9"), "key"), ("÷", lambda: self._append("/"), "op"),
             ("π", lambda: self._append("π"), "fn"), ("e", lambda: self._append("e"), "fn")],
            [("4", lambda: self._append("4"), "key"), ("5", lambda: self._append("5"), "key"),
             ("6", lambda: self._append("6"), "key"), ("×", lambda: self._append("*"), "op"),
             ("(", lambda: self._append("("), "fn"), (")", lambda: self._append(")"), "fn")],
            [("1", lambda: self._append("1"), "key"), ("2", lambda: self._append("2"), "key"),
             ("3", lambda: self._append("3"), "key"), ("−", lambda: self._append("-"), "op"),
             ("±", self._toggle_sign, "fn"), ("%", lambda: self._append("%"), "fn")],
            [("0", lambda: self._append("0"), "key", 2), (".", lambda: self._append("."), "key"),
             ("+", lambda: self._append("+"), "op"), ("=", self._calculate, "equals", 2)],
        ]

        for row_index, row in enumerate(layout):
            col_index = 0
            for item in row:
                text, command, style = item[:3]
                span = item[3] if len(item) > 3 else 1
                button = self._button(keys, text, command, style=style)
                button.grid(row=row_index, column=col_index, columnspan=span, sticky="nsew", padx=4, pady=4)
                col_index += span

    def _button(self, parent, text, command, style="key"):
        colors = {
            "key": ("#26343d", "#edf4f5"),
            "fn": ("#2d3140", "#edf4f5"),
            "op": ("#246f7d", "#edf4f5"),
            "equals": ("#d58b28", "#111111"),
            "danger": ("#8b3941", "#edf4f5"),
            "mode": ("#202b32", "#98abb2"),
            "mode_active": ("#246f7d", "#ffffff"),
        }
        bg, fg = colors[style]
        return tk.Button(
            parent,
            text=text,
            command=command,
            bg=bg,
            fg=fg,
            activebackground=bg,
            activeforeground=fg,
            relief="flat",
            borderwidth=0,
            font=("Arial", 13, "bold"),
            cursor="hand2",
        )

    def _bind_keys(self):
        self.bind("<Return>", lambda event: self._calculate())
        self.bind("<Escape>", lambda event: self._clear_all())
        self.bind("<BackSpace>", lambda event: self._backspace())

        for key in "0123456789+-*/^().%":
            self.bind(key, lambda event, value=key: self._append(value))
        self.bind("p", lambda event: self._append("π"))

    def _set_angle_mode(self, mode):
        self.angle_mode.set(mode)
        self._update_mode_buttons()
        self._update_display()

    def _update_mode_buttons(self):
        active = {"bg": "#246f7d", "fg": "#ffffff", "activebackground": "#246f7d"}
        inactive = {"bg": "#202b32", "fg": "#98abb2", "activebackground": "#202b32"}
        self.deg_button.configure(**(active if self.angle_mode.get() == "DEG" else inactive))
        self.rad_button.configure(**(active if self.angle_mode.get() == "RAD" else inactive))

    def _append(self, token):
        if self.just_evaluated and (token[0].isdigit() or token[0] in ".(πe" or token[0].isalpha()):
            self.expression = ""
        self.just_evaluated = False
        self.expression += token
        self._update_display()

    def _clear_all(self):
        self.expression = ""
        self.just_evaluated = False
        self._update_display(preview=False)

    def _clear_entry(self):
        if self.expression.endswith("("):
            self.expression = self.expression[:-1]
            while self.expression and self.expression[-1].isalpha():
                self.expression = self.expression[:-1]
        else:
            self.expression = self.expression[:-1]
        self.just_evaluated = False
        self._update_display()

    def _backspace(self):
        self.expression = self.expression[:-1]
        self.just_evaluated = False
        self._update_display()

    def _toggle_sign(self):
        self.expression = f"-({self.expression})" if self.expression else "-"
        self.just_evaluated = False
        self._update_display()

    def _copy_result(self):
        self.clipboard_clear()
        self.clipboard_append(self.result_label.cget("text"))

    def _memory(self, action):
        current = self._safe_evaluate(self.expression or "0")
        if action == "clear":
            self.memory = 0.0
        elif action == "recall":
            self.expression += self._format_number(self.memory)
        elif action == "add":
            self.memory += current
        elif action == "subtract":
            self.memory -= current
        self._update_display()

    def _calculate(self):
        try:
            value = self._evaluate(self.expression)
            self.expression = self._format_number(value)
            self.expression_label.configure(text=self.expression)
            self.result_label.configure(text=self.expression)
            self.just_evaluated = True
        except CalculatorError as error:
            self.result_label.configure(text=str(error))

    def _update_display(self, preview=True):
        self.status_label.configure(
            text=f"{self.angle_mode.get()}        M: {self._format_number(self.memory)}"
        )
        self.expression_label.configure(text=self.expression or "0")
        self._update_mode_buttons()

        if not self.expression:
            self.result_label.configure(text="0")
            return

        if preview:
            try:
                value = self._evaluate(self.expression)
                self.result_label.configure(text=self._format_number(value))
            except CalculatorError:
                self.result_label.configure(text="")

    def _safe_evaluate(self, expression):
        try:
            return self._evaluate(expression)
        except CalculatorError:
            return 0.0

    def _evaluate(self, expression):
        if not expression.strip():
            return 0.0
        parser = Parser(tokenize(expression), self.angle_mode.get())
        value = parser.parse_expression()
        if not parser.is_at_end():
            raise CalculatorError("수식을 확인하세요")
        if not math.isfinite(value):
            raise CalculatorError("정의되지 않음")
        return value

    @staticmethod
    def _format_number(value):
        if value == 0:
            return "0"
        if not math.isfinite(value):
            return str(value)
        if abs(value) >= 1e12 or abs(value) < 1e-9:
            return f"{value:.8e}".replace(".00000000e", "e")
        return f"{value:.12g}"


class CalculatorError(Exception):
    pass


def tokenize(expression):
    tokens = []
    index = 0
    functions = {"sin", "cos", "tan", "asin", "acos", "atan", "log", "ln", "sqrt", "abs"}

    while index < len(expression):
        char = expression[index]

        if char.isspace():
            index += 1
            continue

        if char.isdigit() or char == ".":
            number = char
            index += 1
            while index < len(expression) and (expression[index].isdigit() or expression[index] == "."):
                number += expression[index]
                index += 1
            try:
                tokens.append(("number", float(number)))
            except ValueError as exc:
                raise CalculatorError("숫자를 확인하세요") from exc
            continue

        if char.isalpha():
            word = char
            index += 1
            while index < len(expression) and expression[index].isalpha():
                word += expression[index]
                index += 1
            if word == "e":
                tokens.append(("number", math.e))
            elif word in functions:
                tokens.append(("function", word))
            else:
                raise CalculatorError("알 수 없는 함수입니다")
            continue

        if char == "π":
            tokens.append(("number", math.pi))
            index += 1
            continue

        if char in "+-*/^()%!":
            tokens.append((char, char))
            index += 1
            continue

        raise CalculatorError("알 수 없는 문자입니다")

    return tokens


class Parser:
    def __init__(self, tokens, angle_mode):
        self.tokens = tokens
        self.angle_mode = angle_mode
        self.position = 0

    def is_at_end(self):
        return self.position >= len(self.tokens)

    def peek(self):
        return None if self.is_at_end() else self.tokens[self.position]

    def match(self, *types):
        token = self.peek()
        if token and token[0] in types:
            self.position += 1
            return token
        return None

    def parse_expression(self):
        value = self.parse_term()
        while True:
            if self.match("+"):
                value += self.parse_term()
            elif self.match("-"):
                value -= self.parse_term()
            else:
                return value

    def parse_term(self):
        value = self.parse_power()
        while True:
            if self.match("*"):
                value *= self.parse_power()
            elif self.match("/"):
                divisor = self.parse_power()
                if divisor == 0:
                    raise CalculatorError("0으로 나눌 수 없습니다")
                value /= divisor
            elif self.match("%"):
                value /= 100
            else:
                return value

    def parse_power(self):
        value = self.parse_unary()
        if self.match("^"):
            value = math.pow(value, self.parse_power())
        return value

    def parse_unary(self):
        if self.match("+"):
            return self.parse_unary()
        if self.match("-"):
            return -self.parse_unary()
        return self.parse_postfix()

    def parse_postfix(self):
        value = self.parse_primary()
        while self.match("!"):
            value = factorial(value)
        return value

    def parse_primary(self):
        number = self.match("number")
        if number:
            return number[1]

        function = self.match("function")
        if function:
            self.match("(")
            value = self.parse_expression()
            if not self.match(")"):
                raise CalculatorError("괄호를 닫아주세요")
            return self.apply_function(function[1], value)

        if self.match("("):
            value = self.parse_expression()
            if not self.match(")"):
                raise CalculatorError("괄호를 닫아주세요")
            return value

        raise CalculatorError("수식을 확인하세요")

    def apply_function(self, name, value):
        def to_radians(number):
            return math.radians(number) if self.angle_mode == "DEG" else number

        def from_radians(number):
            return math.degrees(number) if self.angle_mode == "DEG" else number

        try:
            if name == "sin":
                return math.sin(to_radians(value))
            if name == "cos":
                return math.cos(to_radians(value))
            if name == "tan":
                return math.tan(to_radians(value))
            if name == "asin":
                return from_radians(math.asin(value))
            if name == "acos":
                return from_radians(math.acos(value))
            if name == "atan":
                return from_radians(math.atan(value))
            if name == "log":
                return math.log10(value)
            if name == "ln":
                return math.log(value)
            if name == "sqrt":
                return math.sqrt(value)
            if name == "abs":
                return abs(value)
        except ValueError as exc:
            raise CalculatorError("정의역을 확인하세요") from exc

        raise CalculatorError("알 수 없는 함수입니다")


def factorial(value):
    if not float(value).is_integer() or value < 0:
        raise CalculatorError("팩토리얼은 0 이상의 정수만 가능합니다")
    value = int(value)
    if value > 170:
        raise CalculatorError("결과가 너무 큽니다")
    return math.factorial(value)


if __name__ == "__main__":
    try:
        ScientificCalculator().mainloop()
    except tk.TclError as exc:
        messagebox.showerror("실행 오류", str(exc))
