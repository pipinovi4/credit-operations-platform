from wizard.step import Step

MASTER_STEPS = [
    # Access code
    Step("access_code"),
    #
    # # Basic identity
    Step("full_name"),
    Step("phone"),
    Step("email"),
    Step("loan_amount"),
    Step("id_number"),
    Step("reg_address"),
    Step("actual_address"),
    Step("dob"),
    Step("marital_status"),

    # # Employment root
    Step("employment_status"),
]

__all__ = ["MASTER_STEPS"]
