from django.db import models


class Status(models.Model):
    name = models.CharField("Название", max_length=100, unique=True)

    class Meta:
        verbose_name = "Статус"
        verbose_name_plural = "Статусы"
        unique_together = ("name",)

    def __str__(self):
        return self.name


class Type(models.Model):
    name = models.CharField("Название", max_length=100, unique=True)

    class Meta:
        verbose_name = "Тип"
        verbose_name_plural = "Типы"
        unique_together = ("name",)

    def __str__(self):
        return self.name


class Category(models.Model):
    name = models.CharField("Название", max_length=100)

    class Meta:
        verbose_name = "Категория"
        verbose_name_plural = "Категории"
        unique_together = ("name",)

    def __str__(self):
        return f"{self.name}"


class Subcategory(models.Model):
    name = models.CharField("Название", max_length=100)
    category = models.ForeignKey(Category, on_delete=models.CASCADE,
                                 verbose_name="Категория",
                                 related_name="subcategories")

    class Meta:
        verbose_name = "Подкатегория"
        verbose_name_plural = "Подкатегории"
        unique_together = ("name", "category")

    def __str__(self):
        return f"{self.name} ({self.category.name})"


class Record(models.Model):
    """Запись о движении денежных средств"""
    date = models.DateField("Дата")
    status = models.ForeignKey(Status, on_delete=models.PROTECT, verbose_name="Статус")
    type = models.ForeignKey(Type, on_delete=models.PROTECT, verbose_name="Тип")
    category = models.ForeignKey(Category, on_delete=models.PROTECT,
                                 verbose_name="Категория")
    subcategory = models.ForeignKey(Subcategory, on_delete=models.PROTECT,
                                    verbose_name="Подкатегория")
    amount = models.DecimalField("Сумма", max_digits=12, decimal_places=2)
    comment = models.TextField("Комментарий", blank=True, default="")

    created_at = models.DateTimeField("Дата создания", auto_now_add=True)
    updated_at = models.DateTimeField("Дата обновления", auto_now=True)

    class Meta:
        verbose_name = "Запись ДДС"
        verbose_name_plural = "Записи ДДС"
        ordering = ["-date", "-created_at"]

    def __str__(self):
        return f"{self.date} | {self.type} | {self.amount}"