# Учебная v1: здесь смешаны тарифы, проверки, JSON, история, меню и ввод/вывод.
# Это усложняет тестирование и изменение кода. В v2 обязанности разнесены.
# Файл короче 200 строк и не содержит функций длиннее 50 строк, поэтому
# формальному критерию размера God-модуля/функции из задания он не соответствует.
import json
import random

# Глобальный список хранит историю только текущего запуска.
orders = []
DATA_FILE = "orders.json"


def calculate_price(weight, distance, service, fragile=False, discount=0):
    if weight <= 0:
        print("Вес должен быть больше нуля")
        return 0
    if distance <= 0:
        print("Расстояние должно быть больше нуля")
        return 0
    # Четыре ветки выбирают тариф; числа в формулах не объясняют свои роли.
    if service == "standard":
        price = 4.5 + weight * 1.25 + distance * 0.08
    elif service == "express":
        price = 8 + weight * 1.75 + distance * 0.12
    elif service == "overnight":
        price = 15 + weight * 2.5 + distance * 0.2
    elif service == "international":
        price = 25 + weight * 4 + distance * 0.35
    else:
        print("Неизвестный тип доставки")
        return 0
    if fragile:
        price = price + 3
    # В v1 скидка ограничивается молча; v2 отклоняет её за пределами 0–50%.
    if discount < 0:
        discount = 0
    if discount > 50:
        discount = 50
    price = price - price * discount / 100
    return round(price, 2)


# Формулы тарифов здесь повторяют calculate_price: изменение легко внести не везде.
def calculate_bulk_prices(packages, service):
    result = []
    for package in packages:
        if package["weight"] > 0 and package["distance"] > 0:
            if service == "standard":
                value = 4.5 + package["weight"] * 1.25 + package["distance"] * 0.08
            elif service == "express":
                value = 8 + package["weight"] * 1.75 + package["distance"] * 0.12
            elif service == "overnight":
                value = 15 + package["weight"] * 2.5 + package["distance"] * 0.2
            elif service == "international":
                value = 25 + package["weight"] * 4 + package["distance"] * 0.35
            else:
                value = 0
            if package.get("fragile", False):
                value = value + 3
            result.append(round(value, 2))
        else:
            result.append(0)
    return result


def save_order(order, filename=DATA_FILE):
    try:
        current = []
        try:
            current = json.load(open(filename))
        # Голый except скрывает причину ошибки, в том числе повреждённый JSON.
        # После этого запись может перезаписать прежние данные пустой историей.
        except:
            current = []
        current.append(order)
        # Файлы открыты без with, поэтому их закрытие не управляется явно.
        json.dump(current, open(filename, "w"))
        print("Заказ сохранён")
    except:
        print("Не удалось сохранить заказ")


# Список по умолчанию создаётся один раз; его изменение сохранилось бы между вызовами.
# Здесь список не изменяется, но такой аргумент всё равно опасен при развитии кода.
def show_history(history=[]):
    if len(history) == 0:
        print("История пока пуста")
    else:
        for item in history:
            print(item)
    return history


# Меню привязано к input и print, поэтому его сложнее тестировать автоматически.
def run():
    print("Сервис доставки")
    while True:
        print("1. Рассчитать доставку")
        print("2. Рассчитать несколько посылок")
        print("3. Показать историю")
        print("4. Выход")
        choice = input("Выберите пункт: ")
        if choice == "1":
            weight = float(input("Вес (кг): "))
            distance = int(input("Расстояние (км): "))
            service = input("Тип (standard/express/overnight/international): ")
            fragile = input("Хрупкая посылка? (да/нет): ") == "да"
            discount = float(input("Скидка (%): "))
            total = calculate_price(weight, distance, service, fragile, discount)
            print("Стоимость: %s руб." % total)
            order = {
                "weight": weight,
                "distance": distance,
                "service": service,
                "price": total,
            }
            orders.append(order)
            save_order(order)
        elif choice == "2":
            count = int(input("Количество посылок: "))
            packages = []
            for number in range(count):
                weight = float(input("Вес посылки: "))
                distance = int(input("Расстояние: "))
                packages.append({"weight": weight, "distance": distance})
            service = input("Тип доставки: ")
            prices = calculate_bulk_prices(packages, service)
            print("Цены: %s" % prices)
        elif choice == "3":
            show_history(orders)
        elif choice == "4":
            print("До свидания")
            break
        else:
            print("Неверный пункт меню")


if __name__ == "__main__":
    run()
