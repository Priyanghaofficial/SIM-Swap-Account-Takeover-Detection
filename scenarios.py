"""Human-readable sample sessions used by the dashboard and CLI."""
from data import FEATURES

SCENARIOS = {
    "normal_login": {
        "description": "Routine login from a familiar device and location.",
        "features": dict(zip(FEATURES, [0, 0, 5, 1, 0, 0, 0, 0.12, 0])),
        "events": ["LOGIN", "BALANCE_CHECK", "LOGOUT"],
    },
    "new_phone": {
        "description": "A genuine user signs in from a newly replaced phone.",
        "features": dict(zip(FEATURES, [0, 1, 12, 1, 0, 0, 0, 0.18, 0])),
        "events": ["LOGIN", "NEW_DEVICE", "OTP_REQUEST", "BALANCE_CHECK", "LOGOUT"],
    },
    "genuine_sim_replacement": {
        "description": "A genuine SIM replacement followed by otherwise routine activity.",
        "features": dict(zip(FEATURES, [1, 0, 8, 1, 0, 0, 0, 0.16, 0])),
        "events": ["LOGIN", "SIM_CHANGE", "OTP_REQUEST", "BALANCE_CHECK", "LOGOUT"],
    },
    "sim_swap_attack": {
        "description": "Recent SIM change followed by an unfamiliar device, credential change and beneficiary activity.",
        "features": dict(zip(FEATURES, [1, 1, 1250, 5, 1, 1, 1, 2.2, 3])),
        "events": ["LOGIN", "SIM_CHANGE", "NEW_DEVICE", "OTP_REQUEST",
                   "PASSWORD_CHANGE", "ADD_BENEFICIARY", "TRANSACTION", "LOGOUT"],
    },
    "early_attack": {
        "description": "Suspicious account-control sequence before a transaction occurs.",
        "features": dict(zip(FEATURES, [1, 1, 890, 4, 1, 1, 1, 0.2, 3])),
        "events": ["LOGIN", "SIM_CHANGE", "NEW_DEVICE", "OTP_REQUEST",
                   "PASSWORD_CHANGE", "ADD_BENEFICIARY", "LOGOUT"],
    },
}
