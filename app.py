from motor_campus import MotorCampus
from mod_cena_base import ModuloCenaBase


def main() -> None:
    motor = MotorCampus("planta_campus_leve.json")
    motor.carregar()

    # Módulos ativos (depois adicionamos mod_modo_criativo, mod_quests, etc.)
    motor.registrar_modulo(ModuloCenaBase(altura_parede_padrao=3.0))

    cena = motor.construir_cena()

    print("=== Base da Cena Carregada ===")
    print(f"Pisos:   {len(cena['pisos'])}")
    print(f"Paredes: {len(cena['paredes'])}")
    print(f"Portas:  {len(cena['portas'])}")


if __name__ == "__main__":
    main()
