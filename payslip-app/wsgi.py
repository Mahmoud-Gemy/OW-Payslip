from payslip_app import create_app

# بنادي على الدالة اللي إحنا لسه شايفينها في __init__.py
app = create_app()

if __name__ == "__main__":
    app.run()
