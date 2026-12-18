from flask import Flask, render_template, request

app = Flask(__name__)

render_template("index.html")

# ---------- CONVERSION FACTORS (to base unit) ----------
# Length: base = meter
LENGTH_UNITS = {
    "millimeter": 0.001,
    "centimeter": 0.01,
    "meter": 1.0,
    "kilometer": 1000.0,
    "inch": 0.0254,
    "foot": 0.3048,
    "yard": 0.9144,
    "mile": 1609.34,
}

# Weight: base = kilogram
WEIGHT_UNITS = {
    "milligram": 0.000001,
    "gram": 0.001,
    "kilogram": 1.0,
    "ounce": 0.0283495,
    "pound": 0.453592,
}

# ---------- TEMPERATURE HELPERS ----------
def celsius_to_fahrenheit(c):
    return (c * 9 / 5) + 32

def fahrenheit_to_celsius(f):
    return (f - 32) * 5 / 9

def celsius_to_kelvin(c):
    return c + 273.15

def kelvin_to_celsius(k):
    return k - 273.15

def fahrenheit_to_kelvin(f):
    return celsius_to_kelvin(fahrenheit_to_celsius(f))

def kelvin_to_fahrenheit(k):
    return celsius_to_fahrenheit(kelvin_to_celsius(k))

# ---------- GENERIC CONVERSION ----------
def convert_generic(value, from_unit, to_unit, units_dict):
    """Convert using base-unit method: value → base → target."""
    base_value = value / units_dict[from_unit]
    return base_value * units_dict[to_unit]

def convert_temperature(value, from_unit, to_unit):
    """Temperature requires step-by-step functions."""
    if from_unit == to_unit:
        return value

    # First convert to Celsius as the central hub
    if from_unit == "Celsius":
        celsius = value
    elif from_unit == "Fahrenheit":
        celsius = fahrenheit_to_celsius(value)
    elif from_unit == "Kelvin":
        celsius = kelvin_to_celsius(value)
    else:
        raise ValueError("Unknown temperature unit")

    # Then from Celsius to the target
    if to_unit == "Celsius":
        return celsius
    elif to_unit == "Fahrenheit":
        return celsius_to_fahrenheit(celsius)
    elif to_unit == "Kelvin":
        return celsius_to_kelvin(celsius)
    else:
        raise ValueError("Unknown temperature unit")

# ---------- FLASK ROUTE ----------
@app.route("/", methods=["GET", "POST"])
def index():
    result = None
    error = None

    if request.method == "POST":
        try:
            value = float(request.form["value"])
            from_unit = request.form["from_unit"]
            to_unit = request.form["to_unit"]
            category = request.form["category"]

            if category == "length":
                result = convert_generic(value, from_unit, to_unit, LENGTH_UNITS)
            elif category == "weight":
                result = convert_generic(value, from_unit, to_unit, WEIGHT_UNITS)
            elif category == "temperature":
                result = convert_temperature(value, from_unit, to_unit)
            else:
                error = "Unknown category"

            if result is not None:
                result = round(result, 4)  # Keep it readable

        except (ValueError, KeyError):
            error = "Invalid input. Please enter a number and select units."

    return render_template(
        "index.html",
        result=result,
        error=error,
        length_units=LENGTH_UNITS.keys(),
        weight_units=WEIGHT_UNITS.keys(),
        temperature_units=["Celsius", "Fahrenheit", "Kelvin"],
    )

if __name__ == "__main__":
    app.run(debug=True)
