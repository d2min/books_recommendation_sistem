import torch

print("=" * 30)
print("ПРОВЕРКА GPU / CUDA")
print("=" * 30)

is_cuda = torch.cuda.is_available()
print(f"CUDA доступен: {is_cuda}")

if is_cuda:
    device_name = torch.cuda.get_device_name(0)
    vram_bytes = torch.cuda.get_device_properties(0).total_memory
    vram_gb = vram_bytes / (1024**3)  # Переводим байты в гигабайты
    
    print(f"Устройство: {device_name}")
    print(f"Всего VRAM: {vram_gb:.2f} ГБ")
else:
    print("Устройство: CPU")
    print("VRAM: Н/Д (используется оперативная память)")
print("=" * 30)