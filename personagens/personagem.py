class Combatente:
    def __init__(self,nome):
      
        # Identificação
        self.nome = nome

        # Progressão
        self.lv = 1
        self.exp = 0
        self.exp_next = 100

        # Status vitais
        self.hp = 100
        self.hp_max = 100

        self.mp = 50
        self.mp_max = 50

        self.vg = 100
        self.vg_max = 100

        # Atributos
        self.constituicao = 10
        self.destreza = 10
        self.forca = 10
        self.carisma = 10
        self.fe = 10
        self.inteligencia = 10
        self.sorte = 10

        # Combate
        self.agilidade = 10 #tempo de recaga ate sua vez e  chancede esquiva

    