from datetime import datetime
from collections import Counter
from pathlib import Path

from ultralytics import YOLO

model = YOLO('yolo12x.pt')


def get_last_image(path_to_dir: str) -> str:
    """
    Возвращает путь к последнему файлу из директории со снимками.
    """
    dir_path = Path(path_to_dir)
    return str(list(dir_path.glob('*.jpg'))[-1])


def detect_cars(model: YOLO, image_path: str) -> int:
    """
    Выполняет обнаружение и подсчёт автомоблией на изображении.
    """

    results = model(image_path, conf=0.55, verbose=False)[0]
    if results.names and results.boxes is not None:
        # список идентификаторов классов объектов
        results.save(filename='result_img.png')
        labels = results.boxes.cls.tolist()
        label_names = [results.names[int(cls)] for cls in labels]
        counts = Counter(label_names)
        cars = counts.get('car')
        if cars is not None:
            return cars
        return 0
    return 0


def get_result(grab_path) -> str:
    """
    Возвращает текстовое сообщение для владельца бота.
    """
    path = Path(get_last_image(grab_path))
    if path.exists():
        timestamp = path.stat().st_mtime
        m_time = datetime.fromtimestamp(timestamp)
        res = detect_cars(model=model, image_path=str(path))
        return f'✅ Текущее количество автомобилей в поле слежения камеры: {res}.\nСнимок был получен {m_time}'
    else:
        return '❌ Изображения с камеры не найдены.'
