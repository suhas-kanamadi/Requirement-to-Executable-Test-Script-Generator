"""
knowledge_base.py
-----------------
Curated test knowledge base entries.
These are embedded into ChromaDB during setup.
Each entry is a real test pattern the RAG system can retrieve.
"""

KNOWLEDGE_BASE = [
    # ── LOGIN / AUTHENTICATION ─────────────────────────────────────────────
    {
        "id": "kb_001",
        "text": "Login with valid username and password. Preconditions: registered user exists. Steps: enter valid email, enter correct password, click login. Expected: user lands on dashboard.",
        "tags": "login positive authentication"
    },
    {
        "id": "kb_002",
        "text": "Login with invalid password. Preconditions: registered user exists. Steps: enter valid email, enter wrong password, click login. Expected: error message 'Invalid credentials' shown, user stays on login page.",
        "tags": "login negative authentication error"
    },
    {
        "id": "kb_003",
        "text": "Login with empty username field. Steps: leave username blank, enter any password, click login. Expected: validation error 'Username is required'.",
        "tags": "login edge boundary validation empty"
    },
    {
        "id": "kb_004",
        "text": "Login with empty password field. Steps: enter valid email, leave password blank, click login. Expected: validation error 'Password is required'.",
        "tags": "login edge boundary validation empty"
    },
    {
        "id": "kb_005",
        "text": "Login with SQL injection in username field. Steps: enter username as ' OR 1=1--, enter any password. Expected: system rejects input, no unauthorized access granted.",
        "tags": "login security edge negative"
    },
    {
        "id": "kb_006",
        "text": "Account lockout after multiple failed login attempts. Steps: attempt login with wrong password 5 times consecutively. Expected: account locked, lockout message displayed.",
        "tags": "login security negative lockout"
    },

    # ── REGISTRATION / SIGNUP ──────────────────────────────────────────────
    {
        "id": "kb_007",
        "text": "Register with all valid details. Steps: fill all required fields with valid data, click register. Expected: account created, confirmation email sent, user redirected.",
        "tags": "registration positive signup"
    },
    {
        "id": "kb_008",
        "text": "Register with already-existing email. Steps: enter an email already in the system, fill other fields, click register. Expected: error 'Email already registered'.",
        "tags": "registration negative duplicate email"
    },
    {
        "id": "kb_009",
        "text": "Register with invalid email format. Steps: enter email without @ symbol, fill other fields, click register. Expected: validation error 'Enter a valid email address'.",
        "tags": "registration edge validation email format"
    },
    {
        "id": "kb_010",
        "text": "Register with password below minimum length. Steps: enter password of 3 characters, fill other fields. Expected: validation error 'Password must be at least 8 characters'.",
        "tags": "registration edge boundary password length"
    },

    # ── PASSWORD RESET ─────────────────────────────────────────────────────
    {
        "id": "kb_011",
        "text": "Password reset with valid registered email. Steps: go to forgot password, enter registered email, click send. Expected: reset link email received within 2 minutes.",
        "tags": "password reset positive email"
    },
    {
        "id": "kb_012",
        "text": "Password reset link expires after 24 hours. Steps: request reset, wait 25 hours, click link. Expected: link expired message shown, user asked to request again.",
        "tags": "password reset edge expiry time boundary"
    },
    {
        "id": "kb_013",
        "text": "Password reset with unregistered email. Steps: enter email not in system, click send. Expected: generic message shown (do not reveal if email exists).",
        "tags": "password reset negative security"
    },

    # ── SEARCH ────────────────────────────────────────────────────────────
    {
        "id": "kb_014",
        "text": "Search with valid keyword that has results. Steps: type a known keyword in search bar, press enter. Expected: relevant results displayed, result count shown.",
        "tags": "search positive results"
    },
    {
        "id": "kb_015",
        "text": "Search with keyword that returns no results. Steps: type a nonsense or rare keyword, press enter. Expected: 'No results found' message shown, no error.",
        "tags": "search negative empty results"
    },
    {
        "id": "kb_016",
        "text": "Search with empty query. Steps: click search with empty search bar. Expected: validation message 'Please enter a search term' or all results shown.",
        "tags": "search edge empty boundary"
    },
    {
        "id": "kb_017",
        "text": "Search results returned within performance threshold. Steps: perform a search query. Expected: results appear within 3 seconds.",
        "tags": "search performance response time"
    },

    # ── FORM SUBMISSION ────────────────────────────────────────────────────
    {
        "id": "kb_018",
        "text": "Submit form with all required fields filled correctly. Steps: fill all fields, click submit. Expected: success message, data saved.",
        "tags": "form positive submission"
    },
    {
        "id": "kb_019",
        "text": "Submit form with missing required fields. Steps: leave one or more required fields empty, click submit. Expected: required field errors highlighted.",
        "tags": "form negative validation required fields"
    },
    {
        "id": "kb_020",
        "text": "Submit form with maximum character limit in text field. Steps: enter exactly the max allowed characters in a text field. Expected: input accepted without truncation.",
        "tags": "form edge boundary max length"
    },
    {
        "id": "kb_021",
        "text": "Submit form with characters exceeding maximum limit. Steps: paste text exceeding max character count. Expected: input truncated or error shown.",
        "tags": "form edge boundary overflow"
    },

    # ── SHOPPING CART / CHECKOUT ───────────────────────────────────────────
    {
        "id": "kb_022",
        "text": "Add item to cart. Steps: open product page, click Add to Cart. Expected: item appears in cart, cart count increments by 1.",
        "tags": "cart positive ecommerce"
    },
    {
        "id": "kb_023",
        "text": "Update item quantity in cart. Steps: change quantity of a cart item to 3. Expected: cart total updates correctly to reflect new quantity.",
        "tags": "cart positive update quantity"
    },
    {
        "id": "kb_024",
        "text": "Remove item from cart. Steps: click remove on a cart item. Expected: item removed, cart total recalculated.",
        "tags": "cart positive remove"
    },
    {
        "id": "kb_025",
        "text": "Checkout with empty cart. Steps: navigate to checkout with no items. Expected: message 'Your cart is empty', redirect to shop.",
        "tags": "cart negative edge empty checkout"
    },

    # ── USER PROFILE ───────────────────────────────────────────────────────
    {
        "id": "kb_026",
        "text": "Update profile with valid data. Steps: go to profile, change name and phone, click save. Expected: success message, changes reflected on profile.",
        "tags": "profile positive update"
    },
    {
        "id": "kb_027",
        "text": "Upload profile picture with valid image format. Steps: upload a JPG or PNG under 5MB. Expected: image saved and displayed.",
        "tags": "profile positive image upload"
    },
    {
        "id": "kb_028",
        "text": "Upload profile picture exceeding file size limit. Steps: upload image over 5MB. Expected: error 'File size must be under 5MB'.",
        "tags": "profile edge boundary file size"
    },

    # ── SESSION / LOGOUT ───────────────────────────────────────────────────
    {
        "id": "kb_029",
        "text": "User session expires after inactivity. Preconditions: user is logged in. Steps: leave session idle for 30 minutes. Expected: user auto-logged out, redirected to login.",
        "tags": "session edge timeout security"
    },
    {
        "id": "kb_030",
        "text": "Logout from active session. Steps: click logout button. Expected: session ended, user redirected to login page, back button does not restore session.",
        "tags": "session positive logout security"
    },

    # ── NOTIFICATIONS ──────────────────────────────────────────────────────
    {
        "id": "kb_031",
        "text": "User receives notification after successful action. Steps: complete a trigger action (e.g. purchase). Expected: notification appears within 5 seconds.",
        "tags": "notification positive"
    },
    {
        "id": "kb_032",
        "text": "User can dismiss a notification. Steps: click the dismiss/close button on a notification. Expected: notification disappears.",
        "tags": "notification positive UI"
    },

    # ── ACCESS CONTROL ─────────────────────────────────────────────────────
    {
        "id": "kb_033",
        "text": "Unauthenticated user tries to access protected page. Steps: navigate to a URL requiring login without being logged in. Expected: redirected to login page.",
        "tags": "access control security negative authentication"
    },
    {
        "id": "kb_034",
        "text": "Regular user tries to access admin panel. Steps: log in as regular user, navigate to /admin. Expected: access denied, 403 or redirect.",
        "tags": "access control security negative role"
    },

    # ── DATA PERSISTENCE ───────────────────────────────────────────────────
    {
        "id": "kb_035",
        "text": "Data persists after page refresh. Steps: enter data in a form, refresh the page. Expected: draft data or saved data still visible.",
        "tags": "persistence positive data"
    },
    {
        "id": "kb_036",
        "text": "Data persists across browser sessions. Steps: enter and save data, close browser, reopen. Expected: saved data still accessible after re-login.",
        "tags": "persistence positive session"
    },

    # ── PAYMENT ───────────────────────────────────────────────────────────
    {
        "id": "kb_037",
        "text": "Payment with valid card details. Steps: enter valid card number, expiry, CVV, click pay. Expected: payment success, confirmation email sent.",
        "tags": "payment positive checkout"
    },
    {
        "id": "kb_038",
        "text": "Payment with expired card. Steps: enter card with past expiry date. Expected: error 'Card has expired', no charge made.",
        "tags": "payment negative validation"
    },
    {
        "id": "kb_039",
        "text": "Payment with insufficient balance. Steps: use card with known insufficient funds. Expected: payment declined message, no order created.",
        "tags": "payment negative balance"
    },

    # ── FILE UPLOAD ────────────────────────────────────────────────────────
    {
        "id": "kb_040",
        "text": "Upload file with unsupported format. Steps: try to upload a .exe or .bat file. Expected: error 'Unsupported file type'.",
        "tags": "upload negative validation file type"
    },
    {
        "id": "kb_041",
        "text": "Upload valid file within size limit. Steps: upload a PDF under 10MB. Expected: file uploaded, success confirmation shown.",
        "tags": "upload positive"
    },

    # ── API / INTEGRATION ─────────────────────────────────────────────────
    {
        "id": "kb_042",
        "text": "API returns correct data for valid request. Steps: send GET request with valid auth token and params. Expected: 200 OK with correct JSON response.",
        "tags": "api positive integration"
    },
    {
        "id": "kb_043",
        "text": "API returns 401 for unauthenticated request. Steps: send request without auth token. Expected: 401 Unauthorized response.",
        "tags": "api negative security authentication"
    },
    {
        "id": "kb_044",
        "text": "API handles invalid parameters gracefully. Steps: send request with missing or malformed parameters. Expected: 400 Bad Request with descriptive error.",
        "tags": "api negative validation"
    },

    # ── PERFORMANCE ────────────────────────────────────────────────────────
    {
        "id": "kb_045",
        "text": "Page loads within acceptable time. Steps: navigate to main page on standard connection. Expected: page fully loaded within 3 seconds.",
        "tags": "performance positive response time"
    },
    {
        "id": "kb_046",
        "text": "System handles concurrent users. Steps: simulate 50 users performing the same action simultaneously. Expected: no errors, response time stays under 5 seconds.",
        "tags": "performance edge load concurrent"
    },

    # ── BOUNDARY VALUES ────────────────────────────────────────────────────
    {
        "id": "kb_047",
        "text": "Input field accepts exactly minimum required characters. Steps: enter exactly 1 character in a field with min=1. Expected: accepted without error.",
        "tags": "boundary edge minimum"
    },
    {
        "id": "kb_048",
        "text": "Input field rejects zero characters when minimum is 1. Steps: submit with empty field that requires at least 1 char. Expected: validation error.",
        "tags": "boundary edge minimum empty"
    },
    {
        "id": "kb_049",
        "text": "Numeric field accepts zero as boundary value. Steps: enter 0 in a numeric field where 0 is allowed. Expected: accepted.",
        "tags": "boundary edge numeric zero"
    },
    {
        "id": "kb_050",
        "text": "Numeric field rejects negative values when only positive allowed. Steps: enter -1 in a quantity field. Expected: validation error 'Value must be positive'.",
        "tags": "boundary edge negative numeric"
    },
]
