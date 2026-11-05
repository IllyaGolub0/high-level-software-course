class Node:
    """Клас для представлення вузла AVL-дерева."""
    def __init__(self, key):
        self.key = key
        self.left = None
        self.right = None
        self.height = 1


class AVLTree:
    """Клас для реалізації самобалансуючого двійкового дерева (AVL-дерева)."""

    def get_height(self, node):
        """Обчислює висоту піддерева."""
        if not node:
            return 0
        return node.height

    def get_balance(self, node):
        """Обчислює фактор балансу вузла (різниця висот лівого та правого піддерев)."""
        if not node:
            return 0
        return self.get_height(node.left) - self.get_height(node.right)

    def rotate_right(self, y):
        """Виконує праве обертання піддерева з коренем у вузлі y."""
        x = y.left
        T2 = x.right

        # Виконуємо обертання
        x.right = y
        y.left = T2

        # Оновлюємо висоти вузлів
        y.height = 1 + max(self.get_height(y.left), self.get_height(y.right))
        x.height = 1 + max(self.get_height(x.left), self.get_height(x.right))

        # Повертаємо новий корінь піддерева
        return x

    def rotate_left(self, x):
        """Виконує ліве обертання піддерева з коренем у вузлі x."""
        y = x.right
        T2 = y.left

        # Виконуємо обертання
        y.left = x
        x.right = T2

        # Оновлюємо висоти вузлів
        x.height = 1 + max(self.get_height(x.left), self.get_height(x.right))
        y.height = 1 + max(self.get_height(y.left), self.get_height(y.right))

        # Повертаємо новий корінь піддерева
        return y

    def insert(self, root, key):
        """
        Рекурсивна функція для вставки нового елемента
        та автоматичного балансування дерева.
        """
        # 1. Звичайна вставка як у стандартному двійковому дереві пошуку (BST)
        if not root:
            return Node(key)
        elif key < root.key:
            root.left = self.insert(root.left, key)
        elif key > root.key:
            root.right = self.insert(root.right, key)
        else:
            # Дублікати ключів не допускаються
            return root

        # 2. Оновлення висоти поточного предка
        root.height = 1 + max(self.get_height(root.left), self.get_height(root.right))

        # 3. Отримання фактора балансу для перевірки, чи став вузол незбалансованим
        balance = self.get_balance(root)

        # 4. Якщо вузол незбалансований, виконуємо один із 4 випадків обертання:

        # Лівий-Лівий випадок (Left Left Case)
        if balance > 1 and key < root.left.key:
            return self.rotate_right(root)

        # Правий-Правий випадок (Right Right Case)
        if balance < -1 and key > root.right.key:
            return self.rotate_left(root)

        # Лівий-Правий випадок (Left Right Case)
        if balance > 1 and key > root.left.key:
            root.left = self.rotate_left(root.left)
            return self.rotate_right(root)

        # Правий-Лівий випадок (Right Left Case)
        if balance < -1 and key < root.right.key:
            root.right = self.rotate_right(root.right)
            return self.rotate_left(root)

        return root

    def pre_order(self, root):
        """Прямий обхід дерева (корінь -> ліве піддерево -> праве піддерево)."""
        res = []
        if root:
            res.append(root.key)
            res = res + self.pre_order(root.left)
            res = res + self.pre_order(root.right)
        return res

    def in_order(self, root):
        """Симетричний обхід дерева (відсортований порядок елементів)."""
        res = []
        if root:
            res = self.in_order(root.left)
            res.append(root.key)
            res = res + self.in_order(root.right)
        return res

    def print_tree(self, node, level=0, prefix="Корінь: "):
        """Візуальне відображення структури дерева у консолі."""
        if node is not None:
            print(" " * (level * 4) + prefix + f"{node.key} (h={node.height}, b={self.get_balance(node)})")
            if node.left is not None or node.right is not None:
                if node.left:
                    self.print_tree(node.left, level + 1, "L--- ")
                else:
                    print(" " * ((level + 1) * 4) + "L--- None")
                if node.right:
                    self.print_tree(node.right, level + 1, "R--- ")
                else:
                    print(" " * ((level + 1) * 4) + "R--- None")


if __name__ == "__main__":
    avl = AVLTree()
    root = None

    # Тестовий набір даних (при звичайному дереві утворився б вироджений список)
    elements = [10, 20, 30, 40, 50, 25]
    print(f"Вставка елементів: {elements}\n")

    for el in elements:
        root = avl.insert(root, el)

    print("Структура збалансованого AVL-дерева:")
    avl.print_tree(root)

    print("\nРезультати обходу дерева:")
    print(f"Прямий обхід (Pre-order): {avl.pre_order(root)}")
    print(f"Симетричний обхід (In-order): {avl.in_order(root)}")
    print(f"Висота дерева: {avl.get_height(root)}")