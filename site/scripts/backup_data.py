import os
import shutil
import time
from datetime import datetime

SOURCE_FILE = 'data/db.json'
BACKUP_ROOT = 'backups'
RETENTION_DAYS = 30
LOG_FILE = 'backups/backup.log'

def setup_simple_logger(log_file):
    """Логгер"""
    os.makedirs(os.path.dirname(log_file), exist_ok=True)
    
    def log(message, level='INFO'):
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        log_entry = f"[{timestamp}] [{level}] {message}"
        print(log_entry)
        
        with open(log_file, 'a', encoding='utf-8') as f:
            f.write(log_entry + '\n')
    
    # Добавляем методы для разных уровней
    log.info = lambda msg: log(msg, 'INFO')
    log.error = lambda msg: log(msg, 'ERROR')
    log.warning = lambda msg: log(msg, 'WARNING')
    log.success = lambda msg: log(msg, 'SUCCESS')
    log.debug = lambda msg: log(msg, 'DEBUG')
    
    return log

def create_backup():
    """Создание бэкапа"""
    # Инициализируем логгер
    logger = setup_simple_logger(LOG_FILE)

    logger.info("ЗАПУСК ПРОЦЕССА БЭКАПА")
    
    # Проверяем исходный файл
    if not os.path.exists(SOURCE_FILE):
        logger.error(f"Исходный файл {SOURCE_FILE} не найден!")
        return False
    
    logger.info(f"Исходный файл найден: {SOURCE_FILE}")
    
    # Создаем папку для бэкапов если нет
    os.makedirs(BACKUP_ROOT, exist_ok=True)
    logger.info(f"Папка для бэкапов: {os.path.abspath(BACKUP_ROOT)}")
    
    # Именуем бэкап с указанием времени
    timestamp = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
    backup_filename = f"{timestamp}_db_backup.zip"
    backup_path = os.path.join(BACKUP_ROOT, backup_filename)
    
    try:
        # Получаем размер исходного файла
        file_size = os.path.getsize(SOURCE_FILE)
        logger.info(f"Размер исходного файла: {file_size} байт")
        
        # Создаем архив
        logger.info(f"Создание архива: {backup_filename}")
        archive_name = os.path.join(BACKUP_ROOT, f"{timestamp}_db_backup")
        shutil.make_archive(archive_name, 'zip', root_dir=os.path.dirname(SOURCE_FILE), base_dir=os.path.basename(SOURCE_FILE))
        
        # Проверяем архив
        if os.path.exists(backup_path):
            backup_size = os.path.getsize(backup_path)
            logger.success(f"Бэкап создан: {backup_path}")
            logger.info(f"Размер бэкапа: {backup_size} байт")
        else:
            logger.error("Архив не был создан!")
            return False
        
        # Очистка старых бэкапов
        cleanup_old_backups(logger)
        
        logger.success("Процесс бэкапа успешно завершен")
        return True
        
    except Exception as e:
        logger.error(f"Ошибка при создании бэкапа: {e}")
        return False

def cleanup_old_backups(logger):
    """Удаляет старые бэкапы"""
    logger.info("Проверка старых бэкапов")
    
    # Рассчитываем время за которым удаляем бэкапы
    now = time.time()
    cutoff_time = now - (RETENTION_DAYS * 86400)
    
    # Проверяем наличие папки с бэкапами
    if not os.path.exists(BACKUP_ROOT):
        logger.warning("Папка с бэкапами не найдена")
        return
    
    # Удаляем старые бэкапы
    deleted_count = 0
    for filename in os.listdir(BACKUP_ROOT):
        if filename.endswith('.zip'):
            file_path = os.path.join(BACKUP_ROOT, filename)
            file_time = os.path.getmtime(file_path)
            file_date = datetime.fromtimestamp(file_time).strftime('%Y-%m-%d')
            
            if file_time < cutoff_time:
                os.remove(file_path)
                deleted_count += 1
                logger.info(f"Удален старый бэкап: {filename} (от {file_date})")
    
    # Логируем результат
    if deleted_count > 0:
        logger.success(f"Удалено старых бэкапов: {deleted_count}")
    else:
        logger.info("Старых бэкапов для удаления не найдено")

if __name__ == "__main__":
    create_backup()