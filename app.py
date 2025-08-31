# app.py
from flask import Flask, jsonify
from flask_cors import CORS
from controller.login import login_bp
from controller.customer import customerf_bp
from controller.sale import sale_bp
from controller.product import product_bp
from controller.category import category_bp
from controller.dashboard import dashboard_bp
from flasgger import Swagger
from flask_restful import Resource, Api

app = Flask(__name__)
CORS(app)

swagger = Swagger(app, template_file='swagger.yml') 


# Register all blueprints
app.register_blueprint(login_bp)
app.register_blueprint(customerf_bp)
app.register_blueprint(sale_bp)
app.register_blueprint(product_bp)
app.register_blueprint(category_bp)
app.register_blueprint(dashboard_bp)

@app.route('/', methods=['GET'])
def default():
    return jsonify('Server is running...')


if __name__ == '__main__':
    app.run(debug=True, port=5000)
