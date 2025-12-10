"""
Сборка portable версии Helper.exe
"""
import os
import sys
import subprocess
import shutil

os.system('chcp 65001 >nul')
sys.stdout.reconfigure(encoding='utf-8')

def build_exe():
    """Сборка portable EXE файла"""
    print("\n" + "="*60)
    print("  СБОРКА Helper (Portable)")
    print("="*60 + "\n")
    
    # Собираем через PyInstaller напрямую
    print("[*] Сборка Helper.exe...\n")
    result = subprocess.run([sys.executable, "-m", "PyInstaller", "Helper.spec", "--noconfirm"], 
                          capture_output=False, text=True)
    
    if result.returncode != 0:
        print("\n❌ Ошибка при сборке EXE")
        return False
    
    # Проверяем наличие файла
    exe_path = "dist/Helper.exe"
    
    print("\n" + "="*60)
    print("  РЕЗУЛЬТАТЫ СБОРКИ")
    print("="*60 + "\n")
    
    if os.path.exists(exe_path):
        size_mb = os.path.getsize(exe_path) / (1024 * 1024)
        print(f"  ✓ Portable версия: {exe_path} ({size_mb:.1f} MB)")
        print("\n  📦 Готово! Можно запускать напрямую или копировать куда угодно")
    else:
        print(f"  ✗ Файл не найден: {exe_path}")
        return False
    
    print("\n" + "="*60)
    print("  ✓ СБОРКА УСПЕШНА!")
    print("="*60 + "\n")
    
    return True

if __name__ == "__main__":
    try:
        success = build_exe()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n❌ ОШИБКА: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
