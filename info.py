import adi

sdr = adi.adrv9009(uri="ip:169.254.59.68")

ctx = sdr.ctx

for dev in ctx.devices:
    print("ID:", dev.id)
    print("NAME:", dev.name)
    print()