
# Approximate horizontal positions for the Alloy Origins Core.
# Values represent key-center positions, not LED indexes.

ROWS = [
    # Function keys
    ["ESC", None, "F1", "F2", "F3", "F4", None,
     "F5", "F6", "F7", "F8", None,
     "F9", "F10", "F11", "F12", None,
     "PRINT SCREEN", "SCROLL LOCK", "PAUSE BREAK"],

    # Number row + navigation
    ["`", "1", "2", "3", "4", "5", "6", "7",
     "8", "9", "0", "-", "=", "BACKSPACE",
     None, "INSERT", "HOME", "PAGE UP"],

    # QWERTY row + navigation
    ["TAB", "Q", "W", "E", "R", "T", "Y",
     "U", "I", "O", "P", "[", "]", "\\",
     None, "DELETE", "END", "PAGE DOWN"],

    # Home row
    ["CAPS LOCK", "A", "S", "D", "F", "G",
     "H", "J", "K", "L", ";", "'", "ENTER"],

    # Shift row + Up arrow
    ["LEFT SHIFT", "Z", "X", "C", "V", "B",
     "N", "M", ",", ".", "/", "RIGHT SHIFT",
     None, None, "UP ARROW"],

    # Bottom row + remaining arrows
    ["LEFT CTRL", "WIN KEY", "LEFT ALT",
     "SPACE", "RIGHT ALT", "FN", "MENU",
     "RIGHT CTRL", None,
     "LEFT ARROW", "DOWN ARROW", "RIGHT ARROW"]
]

KEY_WIDTHS = {
    "TAB": 1.5,
    "CAPS LOCK": 1.75,
    "ENTER": 2.25,
    "LEFT SHIFT": 2.25,
    "RIGHT SHIFT": 2.75,
    "BACKSPACE": 2.0,
    "\\": 1.5,
    "SPACE": 6.25,
    "LEFT CTRL": 1.25,
    "RIGHT CTRL": 1.25,
}



def get_key_positions():
    positions = {}
    row_positions = []
    max_width = 0

    # Calculate the horizontal positions for each row
    for row in ROWS:
        x = 0
        current_row = {}

        for key in row:
            if key is None:
                x += 0.5
                continue

            width = KEY_WIDTHS.get(key, 1.0)
            center_x = x + width / 2

            current_row[key] = center_x
            x += width

        # These lines must be inside the outer loop
        row_positions.append(current_row)
        max_width = max(max_width, x)

    # Normalize X and Y coordinates
    for row_index, row in enumerate(row_positions):
        y = row_index / max(len(row_positions) - 1, 1)

        for key, center_x in row.items():
            positions[key] = (center_x / max_width, y)

    return positions




