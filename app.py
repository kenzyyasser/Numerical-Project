import streamlit as st
import math

# ================= MATHEMATICAL LOGIC =================
def get_function(expr):
    def f(x):
        return eval(expr, {"x": x, "math": math})
    return f

def bisection(f, a, b, tol, max_iter):
    steps = []
    try:
        if f(a) * f(b) >= 0:
            return None, ["Invalid interval: f(a) and f(b) must have opposite signs."]
        for i in range(max_iter):
            c = (a + b) / 2
            steps.append(f"Iter {i}: a={a:.6f}, b={b:.6f}, c={c:.6f}, f(c)={f(c):.6f}")
            if abs(f(c)) < tol: return c, steps
            if f(a) * f(c) < 0: b = c
            else: a = c
        return c, steps
    except Exception as e: return None, [str(e)]

def false_position(f, a, b, tol, max_iter):
    steps = []
    try:
        if f(a) * f(b) >= 0: return None, ["Invalid interval"]
        for i in range(max_iter):
            c = (a*f(b) - b*f(a)) / (f(b) - f(a))
            steps.append(f"Iter {i}: c={c:.6f}, f(c)={f(c):.6f}")
            if abs(f(c)) < tol: return c, steps
            if f(a) * f(c) < 0: b = c
            else: a = c
        return c, steps
    except Exception as e: return None, [str(e)]

def derivative(f, x):
    h = 1e-6
    return (f(x+h) - f(x-h)) / (2*h)

def newton(f, x0, tol, max_iter):
    steps = []
    x = x0
    try:
        for i in range(max_iter):
            d = derivative(f, x)
            if abs(d) < 1e-10: return None, ["Zero derivative"]
            x_new = x - f(x)/d
            steps.append(f"Iter {i}: x={x:.6f}, x_new={x_new:.6f}")
            if abs(f(x_new)) < tol: return x_new, steps
            x = x_new
        return x, steps
    except Exception as e: return None, [str(e)]

def secant(f, x0, x1, tol, max_iter):
    steps = []
    try:
        for i in range(max_iter):
            if abs(f(x1) - f(x0)) < 1e-10: return None, ["Division by zero"]
            x2 = x1 - f(x1)*(x1-x0)/(f(x1)-f(x0))
            steps.append(f"Iter {i}: x2={x2:.6f}")
            if abs(f(x2)) < tol: return x2, steps
            x0, x1 = x1, x2
        return x2, steps
    except Exception as e: return None, [str(e)]

def linear_regression(x, y):
    n = len(x)
    sum_x, sum_y = sum(x), sum(y)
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
            if i != j: term *= (xp - x[j])/(x[i] - x[j])
        yp += term
        steps.append(f"L{i} = {term:.6f}")
    return yp, steps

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
    if n % 2 != 0: return None, ["Error: 'n' must be even for Simpson's Rule."]
    h = (b - a) / n
    result = f(a) + f(b)
    steps = []
    for i in range(1, n):
        xi = a + i*h
        fx = f(xi)
        if i % 2 == 0: result += 2 * fx
        else: result += 4 * fx
        steps.append(f"x{i}={xi:.4f}, f={fx:.4f}")
    I = (h / 3) * result
    return I, steps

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

# ================= STREAMLIT UI =================
st.set_page_config(page_title="Numerical Methods Solver", layout="wide")

if 'output' not in st.session_state:
    st.session_state.output = ""

st.title("🧮 Professional Numerical Methods Solver")
st.markdown("---")

# 1. Main Mode Selection (Main Screen)
mode = st.selectbox("🎯 Select Mode", 
    ["Root Finding", "Curve Fitting", "Interpolation", "Differentiation", "Integration", "ODE Solver"])

st.write("### 🛠 Parameters")
# Create a box for parameters using an expander or just columns
with st.container():
    col_a, col_b, col_c = st.columns([1, 1, 1])
    
    output_text = ""

    if mode == "Root Finding":
        with col_a:
            func_input = st.text_input("f(x):", value="x**2 - 4")
            method = st.selectbox("Method", ["Bisection", "False Position", "Newton", "Secant"])
        
        with col_b:
            if method in ["Bisection", "False Position"]:
                a_in = st.number_input("a (Lower)", value=0.0)
                b_in = st.number_input("b (Upper)", value=3.0)
            elif method == "Newton":
                x0_in = st.number_input("x0 (Initial)", value=1.0)
                b_in, a_in = 0, 0 # placeholders
            elif method == "Secant":
                x0_in = st.number_input("x0", value=1.0)
                x1_in = st.number_input("x1", value=2.0)
        
        with col_c:
            tol_in = st.number_input("Tolerance", value=1e-6, format="%.1e")
            max_iter_in = st.number_input("Max Iterations", value=50)

        if st.button("🚀 Solve", use_container_width=True):
            f = get_function(func_input)
            if method == "Bisection": res, steps = bisection(f, a_in, b_in, tol_in, max_iter_in)
            elif method == "False Position": res, steps = false_position(f, a_in, b_in, tol_in, max_iter_in)
            elif method == "Newton": res, steps = newton(f, x0_in, tol_in, max_iter_in)
            elif method == "Secant": res, steps = secant(f, x0_in, x1_in, tol_in, max_iter_in)
            
            st.session_state.output = "\n".join(steps)
            if res is not None: st.session_state.output += f"\n\n=== RESULT ===\nRoot ≈ {res}"

    elif mode == "Curve Fitting":
        with col_a:
            x_input = st.text_input("X values (comma separated)", value="1, 2, 3, 4")
        with col_b:
            y_input = st.text_input("Y values (comma separated)", value="2, 4, 5, 4")
        
        if st.button("🚀 Solve", use_container_width=True):
            xs = [float(i) for i in x_input.split(",")]
            ys = [float(i) for i in y_input.split(",")]
            a_reg, b_reg = linear_regression(xs, ys)
            st.session_state.output = f"=== RESULT ===\nLinear Model: y = {a_reg:.4f}x + {b_reg:.4f}"

    elif mode == "Interpolation":
        with col_a:
            x_input = st.text_input("X values", value="1, 2, 3")
            y_input = st.text_input("Y values", value="1, 4, 9")
        with col_b:
            xp_in = st.number_input("Target x (xp)", value=2.5)
        
        if st.button("🚀 Solve", use_container_width=True):
            xs = [float(i) for i in x_input.split(",")]
            ys = [float(i) for i in y_input.split(",")]
            yp, steps = lagrange_interpolation(xs, ys, xp_in)
            st.session_state.output = "\n".join(steps) + f"\n\n=== RESULT ===\nf({xp_in}) ≈ {yp}"

    elif mode == "Differentiation":
        with col_a:
            func_input = st.text_input("f(x):", value="x**2")
        with col_b:
            x_val = st.number_input("x", value=2.0)
        with col_c:
            h_val = st.number_input("h", value=0.1)
        
        if st.button("🚀 Solve", use_container_width=True):
            f = get_function(func_input)
            fwd = (f(x_val+h_val) - f(x_val))/h_val
            bwd = (f(x_val) - f(x_val-h_val))/h_val
            cen = (f(x_val+h_val) - f(x_val-h_val))/(2*h_val)
            st.session_state.output = f"Forward Diff: {fwd}\nBackward Diff: {bwd}\nCentral Diff: {cen}\n\n=== RESULT ===\nBest Derivative ≈ {cen}"

    elif mode == "Integration":
        with col_a:
            func_input = st.text_input("f(x):", value="x**2")
            int_method = st.selectbox("Method", ["Trapezoidal", "Simpson"])
        with col_b:
            a_in = st.number_input("a (Lower)", value=0.0)
            b_in = st.number_input("b (Upper)", value=1.0)
        with col_c:
            n_in = st.number_input("n (Intervals)", value=4)
        
        if st.button("🚀 Solve", use_container_width=True):
            f = get_function(func_input)
            if int_method == "Trapezoidal": I, steps = trapezoidal(f, a_in, b_in, n_in)
            else: I, steps = simpson(f, a_in, b_in, n_in)
            if I is not None:
                st.session_state.output = "\n".join(steps) + f"\n\n=== RESULT ===\nIntegral ≈ {I}"
            else: st.error(steps[0])

    elif mode == "ODE Solver":
        with col_a:
            func_input = st.text_input("f(x, y):", value="x + y")
            ode_method = st.selectbox("Method", ["Euler", "RK4"])
        with col_b:
            x0_in = st.number_input("x0", value=0.0)
            y0_in = st.number_input("y0", value=1.0)
        with col_c:
            h_in = st.number_input("h (Step)", value=0.1)
            n_in = st.number_input("n (Steps)", value=10)
        
        if st.button("🚀 Solve", use_container_width=True):
            f = lambda x, y: eval(func_input, {"x": x, "y": y, "math": math})
            if ode_method == "Euler": res, steps = euler(f, x0_in, y0_in, h_in, n_in)
            else: res, steps = rk4(f, x0_in, y0_in, h_in, n_in)
            st.session_state.output = "\n".join(steps) + f"\n\n=== RESULT ===\nFinal y ≈ {res}"

st.markdown("---")
st.write("### 📊 Results")

if st.session_state.output:
    st.code(st.session_state.output, language='text')
    st.download_button("💾 Download Result (.txt)", st.session_state.output, file_name="result.txt")
    
    
    #streamlit run app.py