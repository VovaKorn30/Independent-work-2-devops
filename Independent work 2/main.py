import json
import csv
import xml.etree.ElementTree as ET
from abc import ABC, abstractmethod


# Клас СТУДЕНТ
class Student:
    def __init__(self, pib, group, birthdate, address=None):
        self.__pib = pib
        self.__group = group
        self.__birthdate = birthdate
        self.__address = address

    def get_pib(self):
        return self.__pib

    def get_group(self):
        return self.__group

    def get_birthdate(self):
        return self.__birthdate

    def get_address(self):
        return self.__address


# Абстрактний клас УСПІШНІСТЬ
class Success(ABC):
    def __init__(self, subjects, grades):
        self._subjects = subjects
        self._grades = grades

    @abstractmethod
    def average_grade(self):
        pass


# Реальна успішність
class RealSuccess(Success):
    def average_grade(self):
        return sum(self._grades) / len(self._grades) if self._grades else 0


# Бажана успішність
class DesiredSuccess(Success):
    def average_grade(self):
        return sum(self._grades) / len(self._grades) if self._grades else 0


# Дані студента
class StudentData:
    def __init__(self, student, real_success, desired_success):
        self.student = student
        self.real_success = real_success
        self.desired_success = desired_success

    def to_dict(self):
        return {
            "ПІБ": self.student.get_pib(),
            "Група": self.student.get_group(),
            "Дата народження": self.student.get_birthdate(),
            "Адреса": self.student.get_address(),
            "Реальна успішність": {
                "Предмети": self.real_success._subjects,
                "Бали": self.real_success._grades,
                "Середній бал": self.real_success.average_grade()
            },
            "Бажана успішність": {
                "Предмети": self.desired_success._subjects,
                "Бали": self.desired_success._grades,
                "Середній бал": self.desired_success.average_grade()
            }
        }


# Абстрактний клас збереження
class DataSaver(ABC):
    @abstractmethod
    def save(self, data, filename):
        pass


# Збереження у JSON
class SaveToJSON(DataSaver):
    def save(self, data, filename):
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=4)


# Збереження у XML
class SaveToXML(DataSaver):
    def save(self, data, filename):
        root = ET.Element("Студент")
        for key, value in data.items():
            if isinstance(value, dict):
                sub_elem = ET.SubElement(root, key)
                for k, v in value.items():
                    if isinstance(v, list):
                        list_elem = ET.SubElement(sub_elem, k)
                        for item in v:
                            item_elem = ET.SubElement(list_elem, "item")
                            item_elem.text = str(item)
                    else:
                        ET.SubElement(sub_elem, k).text = str(v)
            else:
                ET.SubElement(root, key).text = str(value)

        tree = ET.ElementTree(root)
        tree.write(filename, encoding="utf-8", xml_declaration=True)


# Збереження у CSV (спрощено: всі дані в один рядок)
class SaveToCSV(DataSaver):
    def save(self, data, filename):
        flat_data = {
            "ПІБ": data["ПІБ"],
            "Група": data["Група"],
            "Дата народження": data["Дата народження"],
            "Адреса": data["Адреса"],
            "Реальні предмети": "; ".join(data["Реальна успішність"]["Предмети"]),
            "Реальні бали": "; ".join(map(str, data["Реальна успішність"]["Бали"])),
            "Реальний середній бал": data["Реальна успішність"]["Середній бал"],
            "Бажані предмети": "; ".join(data["Бажана успішність"]["Предмети"]),
            "Бажані бали": "; ".join(map(str, data["Бажана успішність"]["Бали"])),
            "Бажаний середній бал": data["Бажана успішність"]["Середній бал"]
        }

        with open(filename, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=flat_data.keys())
            writer.writeheader()
            writer.writerow(flat_data)


# ---------- Виконання ----------
if __name__ == "__main__":
    # Студент
    student = Student("Корнєєв Володимир Олексійович", "ПДМ-51", "2002-11-23", "Одеса, Україна")

    # Успішність
    real = RealSuccess(["Математика", "Фізика", "Програмування"], [82, 76, 91])
    desired = DesiredSuccess(["Математика", "Фізика", "Програмування"], [95, 90, 100])

    # Дані студента
    data = StudentData(student, real, desired).to_dict()

    # Формування імені файлу
    filename_base = "Kornieiev_Volodymyr_Oleksiiovych_" + student.get_group() + "_IV-2"

    # Збереження
    SaveToJSON().save(data, filename_base + ".json")
    SaveToXML().save(data, filename_base + ".xml")
    SaveToCSV().save(data, filename_base + ".csv")

    print("Дані збережено у JSON, XML та CSV.")
