import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import math

# ================= FUNCTION =================
def get_function(expr):
    def f(x):
        return eval(expr, {"x": x, "math": math})
    return f

# ================= ROOT METHODS =================
def bisection(f, a, b, tol, max_iter):
    steps = []
    if f(a) * f(b) >= 0:
        return None, ["Invalid interval: f(a) and f(b) must have opposite signs."]

    for i in range(max_iter):
        c = (a + b) / 2
        steps.append(f"Iter {i}: a={a:.6f}, b={b:.6f}, c={c:.6f}, f(c)={f(c):.6f}")

        if abs(f(c)) < tol:
            return c, steps

        if f(a) * f(c) < 0:
            b = c
        else:
            a = c
    return c, steps

def false_position(f, a, b, tol, max_iter):
    steps = []
    if f(a) * f(b) >= 0:
        return None, ["Invalid interval"]

    for i in range(max_iter):
        c = (a*f(b) - b*f(a)) / (f(b) - f(a))
        steps.append(f"Iter {i}: c={c:.6f}, f(c)={f(c):.6f}")

        if abs(f(c)) < tol:
            return c, steps

        if f(a) * f(c) < 0:
            b = c
        else:
            a = c
    return c, steps

def derivative(f, x):
    h = 1e-6
    return (f(x+h) - f(x-h)) / (2*h)

def newton(f, x0, tol, max_iter):
    steps = []
    x = x0
    for i in range(max_iter):
        d = derivative(f, x)
        if abs(d) < 1e-10:
            return None, ["Zero derivative"]
        x_new = x - f(x)/d
        steps.append(f"Iter {i}: x={x:.6f}, x_new={x_new:.6f}")
        if abs(f(x_new)) < tol:
            return x_new, steps
        x = x_new
    return x, steps

def secant(f, x0, x1, tol, max_iter):
    steps = []
    for i in range(max_iter):
        if abs(f(x1) - f(x0)) < 1e-10:
            return None, ["Division by zero"]
        x2 = x1 - f(x1)*(x1-x0)/(f(x1)-f(x0))
        steps.append(f"Iter {i}: x2={x2:.6f}")
        if abs(f(x2)) < tol:
            return x2, steps
        x0, x1 = x1, x2
    return x2, steps

# ================= REGRESSION & INTERPOLATION =================
def linear_regression(x, y):
    n = len(x)
    sum_x = sum(x)
    sum_y = sum(y)
    sum_x2 = sum([i**2 for i in x])
    sum_xy = sum([x[i]*y[i] for i in range(n)])
    a = (n*sum_xy - sum_x*sum_y) / (n*sum_x2 - sum_x**2)
    b = (sum_y - a*sum_x) / n
    return a, b

def lagrange_interpolation(x, y, xp):
    n = len(x)
    yp = 0
    steps = []
    for i in range(n):
        term = y[i]
        for j in range(n):
            if i != j:
                term *= (xp - x[j])/(x[i] - x[j])
        yp += term
        steps.append(f"L{i} = {term:.6f}")
    return yp, steps

# ================= DIFFERENTIATION & INTEGRATION =================
def numerical_diff(f, x, h):
    forward = (f(x+h) - f(x))/h
    backward = (f(x) - f(x-h))/h
    central = (f(x+h) - f(x-h))/(2*h)
    steps = [f"Forward = {forward}", f"Backward = {backward}", f"Central = {central}"]
    return forward, backward, central, steps

def trapezoidal(f, a, b, n):
    h = (b - a) / n
    result = f(a) + f(b)
    steps = []
    for i in range(1, n):
        xi = a + i*h
        fx = f(xi)
        result += 2 * fx
        steps.append(f"x{i}={xi:.4f}, f={fx:.4f}")
    I = (h / 2) * result
    return I, steps

def simpson(f, a, b, n):
    if n % 2 != 0:
        return None, ["Error: 'n' must be even for Simpson's Rule."]
    h = (b - a) / n
    result = f(a) + f(b)
    steps = []
    for i in range(1, n):
        xi = a + i*h
        fx = f(xi)
        if i % 2 == 0:
            result += 2 * fx
        else:
            result += 4 * fx
        steps.append(f"x{i}={xi:.4f}, f={fx:.4f}")
    I = (h / 3) * result
    return I, steps

# ================= ODE METHODS =================
def euler(f, x0, y0, h, n):
    x, y = x0, y0
    steps = []
    for i in range(n):
        y_new = y + h * f(x, y)
        steps.append(f"Step {i}: x={x:.2f}, y={y:.4f} → {y_new:.4f}")
        x += h
        y = y_new
    return y, steps

def rk4(f, x0, y0, h, n):
    x, y = x0, y0
    steps = []
    for i in range(n):
        k1 = h * f(x, y)
        k2 = h * f(x + h/2, y + k1/2)
        k3 = h * f(x + h/2, y + k2/2)
        k4 = h * f(x + h, y + k3)
        y_new = y + (k1 + 2*k2 + 2*k3 + k4)/6
        steps.append(f"Step {i}: x={x:.2f}, y={y:.4f} → {y_new:.4f}")
        x += h
        y = y_new
    return y, steps

# ================= UI LOGIC =================
def update_fields(event=None):
    mode = combo_mode.get()
    for widget in frame_inputs.winfo_children():
        widget.grid_remove()

    row = 0
    if mode != "Curve Fitting" and mode != "Interpolation":
        lbl_func.grid(row=row, column=0, sticky="e")
        entry_func.grid(row=row, column=1)
        row += 1

    if mode == "Root Finding":
        lbl_method.grid(row=row, column=0, sticky="e")
        combo_method.grid(row=row, column=1)
        row += 1
        method = combo_method.get()
        if method in ["Bisection", "False Position"]:
            lbl_a.grid(row=row, column=0, sticky="e"); entry_a.grid(row=row, column=1); row += 1
            lbl_b.grid(row=row, column=0, sticky="e"); entry_b.grid(row=row, column=1); row += 1
        elif method == "Newton":
            lbl_x0.grid(row=row, column=0, sticky="e"); entry_x0.grid(row=row, column=1); row += 1
        elif method == "Secant":
            lbl_x0.grid(row=row, column=0, sticky="e"); entry_x0.grid(row=row, column=1); row += 1
            lbl_x1.grid(row=row, column=0, sticky="e"); entry_x1.grid(row=row, column=1); row += 1
        lbl_tol.grid(row=row, column=0, sticky="e"); entry_tol.grid(row=row, column=1); row += 1
        lbl_iter.grid(row=row, column=0, sticky="e"); entry_iter.grid(row=row, column=1); row += 1

    elif mode == "Curve Fitting":
        lbl_x.grid(row=row, column=0, sticky="e"); entry_x.grid(row=row, column=1); row += 1
        lbl_y.grid(row=row, column=0, sticky="e"); entry_y.grid(row=row, column=1); row += 1

    elif mode == "Interpolation":
        lbl_x.grid(row=row, column=0, sticky="e"); entry_x.grid(row=row, column=1); row += 1
        lbl_y.grid(row=row, column=0, sticky="e"); entry_y.grid(row=row, column=1); row += 1
        lbl_xp.grid(row=row, column=0, sticky="e"); entry_xp.grid(row=row, column=1); row += 1

    elif mode == "Differentiation":
        lbl_xp.grid(row=row, column=0, sticky="e"); entry_xp.grid(row=row, column=1); row += 1
        lbl_h.grid(row=row, column=0, sticky="e"); entry_h.grid(row=row, column=1); row += 1

    elif mode == "Integration":
        lbl_int.grid(row=row, column=0, sticky="e"); combo_int.grid(row=row, column=1); row += 1
        lbl_a.grid(row=row, column=0, sticky="e"); entry_a.grid(row=row, column=1); row += 1
        lbl_b.grid(row=row, column=0, sticky="e"); entry_b.grid(row=row, column=1); row += 1
        lbl_n.grid(row=row, column=0, sticky="e"); entry_n.grid(row=row, column=1); row += 1

    elif mode == "ODE Solver":
        lbl_ode.grid(row=row, column=0, sticky="e"); combo_ode.grid(row=row, column=1); row += 1
        lbl_x0.grid(row=row, column=0, sticky="e"); entry_x0.grid(row=row, column=1); row += 1
        lbl_y0.grid(row=row, column=0, sticky="e"); entry_y0.grid(row=row, column=1); row += 1
        lbl_h.grid(row=row, column=0, sticky="e"); entry_h.grid(row=row, column=1); row += 1
        lbl_n.grid(row=row, column=0, sticky="e"); entry_n.grid(row=row, column=1); row += 1

def solve():
    try:
        output.delete(1.0, tk.END)
        mode = combo_mode.get()

        # Validation for empty function
        if mode not in ["Curve Fitting", "Interpolation"] and entry_func.get().strip() == "":
            messagebox.showerror("Error", "Please enter the function first!")
            return

        if mode == "Root Finding":
            f = get_function(entry_func.get())
            method = combo_method.get()
            tol, max_iter = float(entry_tol.get()), int(entry_iter.get())
            if method == "Bisection": root, steps = bisection(f, float(entry_a.get()), float(entry_b.get()), tol, max_iter)
            elif method == "False Position": root, steps = false_position(f, float(entry_a.get()), float(entry_b.get()), tol, max_iter)
            elif method == "Newton": root, steps = newton(f, float(entry_x0.get()), tol, max_iter)
            elif method == "Secant": root, steps = secant(f, float(entry_x0.get()), float(entry_x1.get()), tol, max_iter)
            
            for s in steps: output.insert(tk.END, s+"\n")
            if root is not None: output.insert(tk.END, f"\n=== RESULT ===\nRoot ≈ {root}\n")
            else: output.insert(tk.END, "\n!!! Error in calculation !!!\n")

        elif mode == "Curve Fitting":
            x, y = list(map(float, entry_x.get().split(','))), list(map(float, entry_y.get().split(',')))
            a, b = linear_regression(x, y)
            output.insert(tk.END, f"=== RESULT ===\nLinear Model: y = {a:.4f}x + {b:.4f}")

        elif mode == "Interpolation":
            x, y = list(map(float, entry_x.get().split(','))), list(map(float, entry_y.get().split(',')))
            xp = float(entry_xp.get())
            yp, steps = lagrange_interpolation(x, y, xp)
            for s in steps: output.insert(tk.END, s+"\n")
            output.insert(tk.END, f"\n=== RESULT ===\nf({xp}) ≈ {yp}")

        elif mode == "Differentiation":
            f = get_function(entry_func.get())
            x, h = float(entry_xp.get()), float(entry_h.get())
            fwd, bwd, cen, steps = numerical_diff(f, x, h)
            for s in steps: output.insert(tk.END, s+"\n")
            output.insert(tk.END, f"\n=== RESULT ===\nCentral Derivative ≈ {cen}")

        elif mode == "Integration":
            f = get_function(entry_func.get())
            a, b, n = float(entry_a.get()), float(entry_b.get()), int(entry_n.get())
            method = combo_int.get()
            if method == "Trapezoidal": I, steps = trapezoidal(f, a, b, n)
            else: I, steps = simpson(f, a, b, n)
            
            if I is None: 
                output.insert(tk.END, f"!!! Error !!!\n{steps[0]}")
            else:
                for s in steps: output.insert(tk.END, s + "\n")
                output.insert(tk.END, f"\n=== RESULT ===\nIntegral ≈ {I}")

        elif mode == "ODE Solver":
            f = lambda x, y: eval(entry_func.get(), {"x": x, "y": y, "math": math})
            x0, y0, h, n = float(entry_x0.get()), float(entry_y0.get()), float(entry_h.get()), int(entry_n.get())
            method = combo_ode.get()
            if method == "Euler": result, steps = euler(f, x0, y0, h, n)
            else: result, steps = rk4(f, x0, y0, h, n)
            for s in steps: output.insert(tk.END, s + "\n")
            output.insert(tk.END, f"\n=== RESULT ===\nFinal y ≈ {result}")

    except Exception as e:
        messagebox.showerror("Error", f"Calculation Error: {str(e)}")

def save_output():
    content = output.get(1.0, tk.END).strip()
    if not content:
        messagebox.showwarning("Empty", "Nothing to save!")
        return
    file = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Text Files", "*.txt")])
    if file:
        with open(file, "w", encoding="utf-8") as f:
            f.write(content)
        messagebox.showinfo("Saved", "File saved successfully!")

# ================= GUI SETTINGS =================
root = tk.Tk()
root.title("Professional Numerical Methods Solver")
root.geometry("800x750")

tk.Label(root, text="Select Mode:", font=("Arial", 10, "bold")).pack(pady=5)
combo_mode = ttk.Combobox(root, values=["Root Finding","Curve Fitting","Interpolation","Differentiation","Integration","ODE Solver"], state="readonly")
combo_mode.pack(pady=5)
combo_mode.bind("<<ComboboxSelected>>", update_fields)

frame_inputs = tk.Frame(root)
frame_inputs.pack(pady=10)

lbl_func = tk.Label(frame_inputs, text="f(x) or f(x,y):")
entry_func = tk.Entry(frame_inputs, width=30)
entry_func.insert(0, "x**2 - 4") # Default function

lbl_method = tk.Label(frame_inputs, text="Method:")
combo_method = ttk.Combobox(frame_inputs, values=["Bisection","False Position","Newton","Secant"], state="readonly")
combo_method.set("Bisection")
combo_method.bind("<<ComboboxSelected>>", update_fields)

lbl_a = tk.Label(frame_inputs, text="a (Lower):")
entry_a = tk.Entry(frame_inputs)
lbl_b = tk.Label(frame_inputs, text="b (Upper):")
entry_b = tk.Entry(frame_inputs)
lbl_x0 = tk.Label(frame_inputs, text="x0 (Start):")
entry_x0 = tk.Entry(frame_inputs)
lbl_x1 = tk.Label(frame_inputs, text="x1 (End):")
entry_x1 = tk.Entry(frame_inputs)
lbl_x = tk.Label(frame_inputs, text="X values (comma separated):")
entry_x = tk.Entry(frame_inputs, width=30)
lbl_y = tk.Label(frame_inputs, text="Y values (comma separated):")
entry_y = tk.Entry(frame_inputs, width=30)
lbl_xp = tk.Label(frame_inputs, text="Target x (xp):")
entry_xp = tk.Entry(frame_inputs)
lbl_h = tk.Label(frame_inputs, text="Step size (h):")
entry_h = tk.Entry(frame_inputs)
entry_h.insert(0, "0.1")
lbl_n = tk.Label(frame_inputs, text="Intervals (n):")
entry_n = tk.Entry(frame_inputs)
entry_n.insert(0, "4")
lbl_int = tk.Label(frame_inputs, text="Int. Method:")
combo_int = ttk.Combobox(frame_inputs, values=["Trapezoidal","Simpson"], state="readonly")
combo_int.set("Trapezoidal")
lbl_y0 = tk.Label(frame_inputs, text="Initial y0:")
entry_y0 = tk.Entry(frame_inputs)
lbl_ode = tk.Label(frame_inputs, text="ODE Method:")
combo_ode = ttk.Combobox(frame_inputs, values=["Euler","RK4"], state="readonly")
combo_ode.set("Euler")
lbl_tol = tk.Label(frame_inputs, text="Tolerance:")
entry_tol = tk.Entry(frame_inputs)
entry_tol.insert(0, "1e-6")
lbl_iter = tk.Label(frame_inputs, text="Max Iterations:")
entry_iter = tk.Entry(frame_inputs)
entry_iter.insert(0, "50")

frame_buttons = tk.Frame(root)
frame_buttons.pack(pady=10)
tk.Button(frame_buttons, text="SOLVE", command=solve, bg="#4CAF50", fg="white", width=15).grid(row=0, column=0, padx=10)
tk.Button(frame_buttons, text="SAVE (.txt)", command=save_output, bg="#2196F3", fg="white", width=15).grid(row=0, column=1, padx=10)

tk.Label(root, text="Results & Steps:").pack()
output = tk.Text(root, height=18, width=90)
output.pack(padx=10, pady=5)

combo_mode.set("Root Finding")
update_fields()
root.mainloop()