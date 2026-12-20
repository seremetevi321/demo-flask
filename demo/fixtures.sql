CREATE TABLE orders (
    order_id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL,
    eval_set TEXT NOT NULL
);

CREATE TABLE products (
    product_id INTEGER PRIMARY KEY,
    product_name TEXT NOT NULL,
    aisle TEXT NOT NULL,
    department TEXT NOT NULL,
    department_rus TEXT NOT NULL
);

CREATE TABLE orders_prior (
    order_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    PRIMARY KEY (order_id, product_id)
);

INSERT INTO orders VALUES
    (11, 1, 'prior'), (12, 1, 'prior'), (13, 1, 'prior'),
    (14, 1, 'train'),
    (21, 2, 'prior'), (22, 2, 'prior'), (23, 2, 'prior'),
    (31, 3, 'test');

INSERT INTO products VALUES
    (1, 'Греческий йогурт', 'yogurt', 'dairy eggs', 'молочные продукты'),
    (2, 'Бананы', 'fresh fruits', 'produce', 'фрукты и овощи'),
    (3, 'Творог', 'packaged cheese', 'dairy eggs', 'молочные продукты'),
    (4, 'Яблоки', 'fresh fruits', 'produce', 'фрукты и овощи'),
    (5, 'Молоко', 'milk', 'dairy eggs', 'молочные продукты'),
    (6, 'Орехи', 'nuts seeds dried fruit', 'snacks', 'снэки'),
    (7, 'Груши', 'fresh fruits', 'produce', 'фрукты и овощи'),
    (8, 'Чай', 'tea', 'beverages', 'напитки'),
    (9, 'Миндаль', 'nuts seeds dried fruit', 'snacks', 'снэки'),
    (10, 'Гречка', 'grains rice dried goods', 'dry goods pasta', 'крупы и макароны'),
    (11, 'Яйца', 'eggs', 'dairy eggs', 'молочные продукты и яйца'),
    (12, 'Ржаной хлеб', 'bread', 'bakery', 'выпечка'),
    (13, 'Томаты', 'fresh vegetables', 'produce', 'фрукты и овощи'),
    (14, 'Огурцы', 'fresh vegetables', 'produce', 'фрукты и овощи'),
    (15, 'Оливковое масло', 'oils vinegars', 'pantry', 'бакалея'),
    (16, 'Салат ромэн', 'fresh vegetables', 'produce', 'фрукты и овощи');

INSERT INTO orders_prior VALUES
    (11, 1), (11, 2), (11, 3), (11, 4), (11, 5), (11, 6),
    (12, 1), (12, 2), (12, 4), (12, 7), (12, 8), (12, 9),
    (13, 1), (13, 2), (13, 10), (13, 11),
    (21, 12), (21, 13), (21, 14), (21, 15),
    (22, 12), (22, 13), (22, 16),
    (23, 12), (23, 14);
