from flask import Flask, request, session, redirect, render_template, jsonify
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from flask_admin import Admin
from flask_admin.contrib.sqla import ModelView
from datetime import datetime


SESSION_USER_ID = 'user_id'
SESSION_USER_NAME = 'user_name'
SESSION_USER_ROLE = 'user_role'

db = SQLAlchemy()
admin = Admin(name='basket')

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = "sqlite:///basket.sqlite3"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = 'SECRET_KEY_1234567890'

user_level_rating = {
    1:{'level':'Початківець <sub>25 балів</sub>', 'min':25, 'points': 0, 'bg':'-secondary', 'css':'fa-regular fa-lemon'},    # https://fontawesome.com/search
    2:{'level':'Новачок <sub>50 балів</sub>', 'min':50, 'points': 0, 'bg':'-info-subtle', 'css':'fa-solid fa-apple-whole'},
    3:{'level':'Досвідчений <sub>75 балів</sub>', 'min':75,'points': 0, 'bg':'-primary-subtle', 'css':'fa-brands fa-pagelines'},
    4:{'level':'Майстер <sub>100 балів</sub>', 'min':100,'points': 0, 'bg':'-warning-subtle', 'css':'fa-solid fa-lemon'},
    5:{'level':'Експерт <sub>125 балів</sub>', 'min':125,'points': 0, 'bg':'-danger-subtle', 'css':'fa-solid fa-leaf'},
    6:{'level':'Лідер <sub>150 балів</sub>', 'min':150, 'points': 0, 'bg':'-info', 'css':'fa-solid fa-seedling'},
    7:{'level':'Чемпіон <sub>200 балів</sub>', 'min':200, 'points': 0, 'bg':'-primary', 'css':'fa-solid fa-spa'},
    8:{'level':'Грандмастер <sub>250 балів</sub>', 'min':250, 'points': 0, 'bg':'-success', 'css':'fa-solid fa-carrot'},
    9:{'level':'Легенда <sub>300 балів</sub>', 'min':300, 'points': 0, 'bg':'-warning', 'css':'fa-solid fa-pepper-hot'},
    10:{'level':'Наймудріший <sub>400 балів</sub>', 'min':400, 'points': 0, 'bg':'-danger', 'css':'fa-solid fa-tree'},
    }

def set_User_level_rating(points=0):
    start_min = 0
    for key, item in user_level_rating.items():
        p = points - item['min']

        if p >= 0:
            item['points'] = 100
        else:
            p = abs(p)
            item['points'] = ((item['min'] - start_min - p) * 100) / (item['min'] - start_min)
        
        if item['points'] < 0:
            item['points'] = 0
            break

        start_min = item['min']



# === MODELS ======================================================================================
class User(db.Model):
    __tablename__ = 'User'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), nullable=False)
    email = db.Column(db.String(150), nullable=False, unique=True)
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.Integer(), nullable=False, default=0)
    description = db.Column(db.String(255), nullable=True)  # може бути порожнім

    def __repr__(self):
        return self.username

    def set_password(self, password):
        self.password = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password, password)


class Basket(db.Model):
    __tablename__ = 'Basket'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer(), nullable=False, default=0)
    points = db.Column(db.Integer(), nullable=False, default=0)
    points_spent = db.Column(db.Integer(), nullable=True, default=0)
    description = db.Column(db.String(255), nullable=True)


class BasketGoods(db.Model):
    __tablename__ = 'BasketGoods'
    id = db.Column(db.Integer, primary_key=True)
    basket_id = db.Column(db.Integer(), nullable=False, default=0)
    goods_id = db.Column(db.Integer(), nullable=False, default=0)


class Goods(db.Model):
    __tablename__ = 'Goods'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    image = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(255), nullable=True)
    price = db.Column(db.Integer, nullable=True)


# --- ADMIN -------------------------------------------------------------------
class UserView(User):
    page_size = 20

    def __str__(self):
        return self.username


class UserModelView(ModelView):
    # поля, які будуть відображатися у таблиці
    column_list = ('id', 'username', 'email', 'description', 'role')
    # поля, які можна редагувати (опціонально)
    form_columns = ('username', 'email', 'role', 'description', 'password')

    def is_accessible(self):
        return True if session.get(SESSION_USER_ROLE) == 1 else False


class BasketView(Basket):
    page_size = 20


class BasketModelView(ModelView):
    def is_accessible(self):
        return True if session.get(SESSION_USER_ROLE) == 1 else False


class BasketGoodsView(BasketGoods):
    page_size = 200


class BasketGoodsModelView(ModelView):
    def is_accessible(self):
        return True if session.get(SESSION_USER_ROLE) == 1 else False


class GoodsView(Goods):
    page_size = 100


class GoodsModelView(ModelView):
    def is_accessible(self):
        return True if session.get(SESSION_USER_ROLE) == 1 else False


admin.add_view(UserModelView(UserView, db.session))
admin.add_view(BasketModelView(BasketView, db.session))
admin.add_view(BasketGoodsModelView(BasketGoodsView, db.session))
admin.add_view(GoodsModelView(GoodsView, db.session))


db.init_app(app)
admin.init_app(app)


#with app.app_context():
#    db.create_all()


# === ROUTES ======================================================================================

@app.route('/')
def baskets_list():
    user_list = User.query.filter(User.role >= 0).all()
    user_basket = Basket.query.all()

    user_list_points = []
    for u in user_list:
        points = '000'
        for b in user_basket:
            if b.user_id == u.id:
                points = str(b.points).zfill(3)
                break

        user_list_points.append({
            "id": u.id,
            "name": u.username,
            "role": u.role,
            "points": points
        })

    bg_image_index = datetime.now().minute // 10

    return render_template('baskets-list.html',
                           page_title='Кошик',
                           user_list_points=user_list_points,
                           css_bd_points=['bg-danger', 'bg-primary', 'bg-success'],
                           bg_image_index=bg_image_index)


@app.route('/basket/<int:user_id>')
def basket_user(user_id):
    user = User.query.filter_by(id=user_id).one()
    basket = Basket.query.filter_by(user_id=user_id).one()

    if user.role == 1:
        return render_template('basket-user-bos.html',
                           page_title='БОС',
                           user=user)

    all_goods = Goods.query.all()
    
    basket_goods = []
    if basket:
        set_User_level_rating(basket.points)

        avialable_points = basket.points - basket.points_spent
        basket.points = str(basket.points).zfill(3)
        basket.points_spent = str(basket.points_spent).zfill(3)
        
        bg = BasketGoods.query.filter_by(basket_id=basket.id).all()
        for b in bg:
            basket_goods.append(b.goods_id)
    
    return render_template('basket-user.html',
                        page_title='Мій кошик',
                        user=user,
                        basket=basket,
                        all_goods=all_goods,                        
                        basket_goods=basket_goods,
                        user_level_rating=user_level_rating,
                        avialable_points=avialable_points)


@app.route('/login', methods=['GET', 'POST'])
def login():
    email = ''
    message = ''

    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        user = User.query.filter_by(email=email).first()

        if not user:
            message = 'Введіть коректний Email!'
        else:
            if not user.check_password(password):
                message = "Введіть коректний пароль!"
            else:
                session[SESSION_USER_ID] = user.id
                session[SESSION_USER_NAME] = user.username
                session[SESSION_USER_ROLE] = user.role
                return redirect('/')

    return render_template('login.html', message=message, page_title='Вхід', email=email)


@app.route('/logout')
def logout():
    session.pop(SESSION_USER_ID, None)
    session.pop(SESSION_USER_NAME, None)
    session.pop(SESSION_USER_ROLE, None)

    return redirect('/')


@app.route('/add_user', methods=['GET', 'POST'])
def adduser():
    if True:
        return redirect('/')

    if request.method == 'POST':

        username = request.form['username']
        email = request.form['email']
        password = request.form['password']

        new_user = User(username=username, email=email, password='', role=0)
        new_user.set_password(password)
        db.session.add(new_user)
        db.session.commit()

        return redirect('/')
    else:
        return render_template('add_user.html', page_title='Реєстрація')


@app.route('/add_remove_points', methods=['GET'])
def add_remove_points():
    if not session.get(SESSION_USER_ROLE):
        return jsonify({'result': False})

    id = request.args.get('id')
    action = request.args.get('action')
    
    basket = Basket.query.filter_by(user_id=id).first()

    if basket:
        if action == 'add':
            basket.points += 1
        elif basket.points > 2:
            basket.points -= 1
    else:
        basket = Basket()
        basket.user_id = int(id)
        basket.points = 1
        basket.points_spent = 0
        basket.description = ''

    db.session.add(basket)
    db.session.commit()

    return jsonify({'result': True})


@app.route('/add_goods', methods=['GET'])
def add_goods():
    if int(request.args.get('userid', 0)) != session[SESSION_USER_ID]:
        return jsonify({'result': False, 'userid':session[SESSION_USER_ID]})

    basket_id = request.args.get('basketid')
    goods_id = request.args.get('goodsid')

    basket = Basket.query.filter_by(id=basket_id).first()
    goods = Goods.query.filter_by(id=goods_id).first()

    if basket and (basket.points - basket.points_spent) >= goods.price:

        basket_goods = BasketGoods.query.filter_by(basket_id=basket_id, goods_id=goods_id).first()
        if not basket_goods:
            basket_goods = BasketGoods(basket_id=basket_id, goods_id=goods_id)
            db.session.add(basket_goods)
            
            basket.points_spent += goods.price
            db.session.add(basket)

            db.session.commit()

        return jsonify({'result': True})
    
    return jsonify({'result': False})


@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404


if __name__ == '__main__':
    app.run(debug=True)

