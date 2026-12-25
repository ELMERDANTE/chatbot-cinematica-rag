# Corpus de cinemática v5 — vista de lectura

Generada a partir de `corpus_v5.jsonl`. Síntesis elaboradas con asistencia de IA y revisadas por el autor; los ejemplos provienen de problemas resueltos de los libros citados. Falta la validación por expertos independientes.

| Subtema | Teoría | Procedimientos | Ejemplos | Total |
|---|---:|---:|---:|---:|
| MRU | 15 | 8 | 7 | 30 |
| MRUV | 16 | 7 | 8 | 31 |
| MVCL | 14 | 4 | 7 | 25 |
| MPCL | 15 | 6 | 7 | 28 |
| MCU | 12 | 4 | 6 | 22 |

# MRU

## Teoría

### CIN-MRU-T001 — Cinemática y movimiento mecánico

*Nivel:* básico · *Fuente:* Física esencial, pp. 91–92; Física: principios con aplicaciones, pp. 19–20

La cinemática estudia cómo se mueven los cuerpos sin analizar las causas que producen o modifican ese movimiento. El movimiento mecánico es el cambio continuo de posición de un cuerpo respecto de otro cuerpo tomado como referencia. Por eso el movimiento es relativo: un pasajero sentado en un bus está en reposo respecto del bus, pero en movimiento respecto de las casas de la calle. Cuando el tamaño y la rotación del cuerpo no influyen en la pregunta, se lo representa como una partícula llamada móvil.

**Error frecuente:** Afirmar que un cuerpo está en movimiento o en reposo sin indicar respecto de qué referencia

### CIN-MRU-T002 — Sistema de referencia y posición

*Nivel:* básico · *Fuente:* Física esencial, pp. 92–93; Física: principios con aplicaciones, pp. 20–21

Para describir un movimiento se necesita un sistema de referencia, formado por un observador o cuerpo de referencia, un instrumento para medir el tiempo (cronómetro) y un sistema de ejes de coordenadas. La posición de un móvil se indica con una coordenada medida desde un origen, con su signo. Elegir qué sentido es positivo es una convención: el resultado físico no cambia si se mantiene la misma elección en todo el problema.

**Error frecuente:** Cambiar el sentido positivo a mitad del problema

### CIN-MRU-T003 — Móvil, trayectoria y recorrido

*Nivel:* básico · *Fuente:* Física esencial, pp. 93–94

El móvil es el cuerpo que experimenta el movimiento mecánico. La trayectoria es la línea imaginaria formada por todas las posiciones por las que pasa el móvil; su forma da nombre al movimiento: rectilíneo, parabólico o circunferencial. El recorrido (e) es la longitud de la trayectoria, es decir, cuántos metros se mueve el móvil siguiendo su camino. Si la trayectoria tiene varios tramos, el recorrido es la suma de las longitudes de todos ellos.

**Relaciones:** e = suma de las longitudes de los tramos de la trayectoria

### CIN-MRU-T004 — Desplazamiento y distancia

*Nivel:* básico · *Fuente:* Física esencial, pp. 93–95; Física: principios con aplicaciones, pp. 20–21

El desplazamiento es un vector que va desde la posición inicial hasta la posición final del móvil; solo depende de dónde empieza y dónde termina, no del camino seguido. La distancia (d) es el módulo del desplazamiento: la longitud del segmento recto que une la partida con la llegada. Siempre se cumple que el recorrido es mayor o igual que la distancia (e ≥ d). Son iguales solo si la trayectoria es rectilínea y el móvil no cambia de sentido. Si el móvil regresa a su punto de partida, la distancia es cero aunque el recorrido sea grande.

**Relaciones:** e ≥ d · en trayectorias con tramos perpendiculares: d = √(a² + b²) (teorema de Pitágoras)

**Error frecuente:** Confundir recorrido con distancia · Sumar los tramos para hallar la distancia en lugar de unir partida y llegada con un segmento

### CIN-MRU-T005 — Rapidez y velocidad

*Nivel:* básico · *Fuente:* Física esencial, pp. 95–97

La rapidez es una magnitud escalar que indica qué tan rápido se mueve un cuerpo; la velocidad es una magnitud vectorial que, además de la rapidez, indica la dirección del movimiento. Dos corredores igual de rápidos que avanzan en direcciones distintas tienen la misma rapidez pero distinta velocidad. En una recta, la dirección se indica con el signo: si dos móviles se mueven con 10 m/s en sentidos opuestos, sus velocidades son +10 m/s y −10 m/s. La velocidad es siempre tangente a la trayectoria.

**Relaciones:** rapidez = módulo de la velocidad

**Error frecuente:** Usar rapidez y velocidad como sinónimos cuando cambia la dirección

### CIN-MRU-T006 — Rapidez media y velocidad media

*Nivel:* intermedio · *Fuente:* Física esencial, pp. 95; Física: principios con aplicaciones, pp. 21–23

La rapidez media es el recorrido dividido entre el tiempo empleado; la velocidad media es el desplazamiento dividido entre ese tiempo, y su módulo es la distancia dividida entre el tiempo. Como e ≥ d, la rapidez media nunca es menor que el módulo de la velocidad media. Cuando el movimiento tiene varios tramos, primero se suman los recorridos (o los desplazamientos) y los tiempos; promediar las rapideces de los tramos solo es correcto si los tiempos de los tramos son iguales.

**Relaciones:** rapidez media = e / Δt · velocidad media = d⃗ / Δt; su módulo es d / Δt

**Error frecuente:** Promediar las rapideces de los tramos sin considerar la duración de cada uno

### CIN-MRU-T007 — Velocidad instantánea; velocidad constante y variable

*Nivel:* intermedio · *Fuente:* Física esencial, pp. 96–97; Física: principios con aplicaciones, pp. 23

La velocidad instantánea es la que tiene el móvil en un instante o en un punto determinado de su trayectoria; su módulo es la lectura de un velocímetro ideal. Se aproxima calculando la velocidad media en intervalos de tiempo cada vez más pequeños. Una velocidad es constante solo si no cambian ni su módulo ni su dirección; si cambia cualquiera de los dos, la velocidad es variable. Por eso, un cuerpo que gira con rapidez constante tiene velocidad variable.

**Error frecuente:** Creer que la velocidad es constante porque la rapidez lo es, aunque cambie la dirección

### CIN-MRU-T008 — Movimiento rectilíneo uniforme (MRU) y sus características

*Nivel:* básico · *Fuente:* Física esencial, pp. 97–98; Física: principios con aplicaciones, pp. 21–27

El movimiento rectilíneo uniforme (MRU) es el que realiza un móvil con velocidad constante. Sus características son: la trayectoria es rectilínea; el módulo y la dirección de la velocidad no cambian; en tiempos iguales recorre distancias iguales; y la distancia recorrida es directamente proporcional al tiempo, de modo que el cociente d/t es constante e igual a la rapidez. Una rapidez de 10 m/s significa que el móvil avanza 10 m cada segundo. En el MRU la aceleración es cero.

**Relaciones:** d/t = constante = v · a = 0

**Condiciones:** Trayectoria rectilínea y velocidad constante

**Error frecuente:** Considerar MRU un movimiento con rapidez constante pero trayectoria curva

### CIN-MRU-T009 — Ecuación del MRU

*Nivel:* básico · *Fuente:* Física esencial, pp. 99

En el MRU, la distancia recorrida es igual a la rapidez multiplicada por el tiempo: d = v·t. De ella se despejan v = d/t y t = d/v. Las unidades deben ser coherentes: metros, segundos y m/s, o bien kilómetros, horas y km/h. Como el movimiento no cambia de sentido, en el MRU la distancia coincide con el recorrido.

**Relaciones:** d = v·t · v = d/t · t = d/v

**Condiciones:** Velocidad constante

**Error frecuente:** Mezclar km/h con segundos o metros sin convertir

### CIN-MRU-T010 — Conversión de unidades de rapidez

*Nivel:* básico · *Fuente:* Física esencial, pp. 99; Física: principios con aplicaciones, pp. 21–25

Para pasar una rapidez de km/h a m/s se multiplica por 5/18, porque 1 km = 1000 m y 1 h = 3600 s. Para pasar de m/s a km/h se multiplica por 18/5. Por ejemplo, 72 km/h = 72·(5/18) = 20 m/s, y 15 m/s = 15·(18/5) = 54 km/h. Conviene convertir antes de reemplazar en cualquier ecuación.

**Relaciones:** v (m/s) = v (km/h) · 5/18 · v (km/h) = v (m/s) · 18/5

### CIN-MRU-T011 — Tiempo de encuentro

*Nivel:* intermedio · *Fuente:* Física esencial, pp. 100

Cuando dos móviles en MRU se mueven en la misma recta y en sentidos opuestos, uno hacia el otro, la distancia que los separa disminuye cada segundo en la suma de sus rapideces. Por eso el tiempo que tardan en encontrarse es la distancia inicial de separación dividida entre la suma de sus rapideces. Ambos emplean el mismo tiempo, y la suma de las distancias que recorren es igual a la separación inicial.

**Relaciones:** t_e = d / (v_A + v_B) · d_A + d_B = d

**Condiciones:** Ambos parten simultáneamente, en MRU y en sentidos opuestos, uno hacia el otro

**Error frecuente:** Restar las rapideces en un problema de encuentro

### CIN-MRU-T012 — Tiempo de alcance

*Nivel:* intermedio · *Fuente:* Física esencial, pp. 100–101

Cuando dos móviles en MRU se mueven en la misma recta y en el mismo sentido, y el de atrás es más rápido, la distancia que los separa disminuye cada segundo en la diferencia de sus rapideces. El tiempo que tarda en alcanzarlo es la distancia inicial de separación dividida entre esa diferencia. El que alcanza recorre la separación inicial más lo que avanzó el otro.

**Relaciones:** t_a = d / (v_A − v_B), con v_A > v_B · d_A = d + d_B

**Condiciones:** Ambos parten simultáneamente, en MRU, en el mismo sentido; el que persigue es más rápido

**Error frecuente:** Sumar las rapideces en un problema de alcance · Plantear alcance cuando el de atrás es más lento: nunca lo alcanza

### CIN-MRU-T013 — Velocidad relativa en una recta

*Nivel:* intermedio · *Fuente:* Física: principios con aplicaciones, pp. 62–63

La velocidad de un móvil A vista desde otro móvil B es la diferencia de sus velocidades medidas desde el suelo: v_A/B = v_A − v_B, usando signos según el sentido. Si van en el mismo sentido, la rapidez relativa es la diferencia de rapideces; si van en sentidos opuestos, es la suma. Esta idea explica las fórmulas del tiempo de encuentro y del tiempo de alcance: la separación disminuye con la rapidez relativa.

**Relaciones:** v_A/B = v_A − v_B (con signos)

### CIN-MRU-T014 — Cuerpos con longitud: trenes, puentes y túneles

*Nivel:* intermedio · *Fuente:* Física esencial, pp. 101–102

Cuando el móvil tiene una longitud que no se puede despreciar, como un tren o un camión, se sigue el movimiento de un solo punto del cuerpo, por ejemplo su parte delantera o trasera. Para pasar junto a un poste, el tren recorre su propia longitud. Para cruzar completamente un puente o un túnel, recorre la longitud del puente más la suya. Para estar completamente dentro de un túnel, el tiempo se calcula con la longitud del túnel menos la del tren.

**Relaciones:** pasar un poste: d = L_tren · cruzar completamente: d = L_puente + L_tren · completamente dentro: d = L_túnel − L_tren

**Error frecuente:** Usar solo la longitud del puente y olvidar la del tren

### CIN-MRU-T015 — Gráfica posición–tiempo en el MRU

*Nivel:* intermedio · *Fuente:* Física: principios con aplicaciones, pp. 36–37

En el MRU, la gráfica de la posición en función del tiempo es una recta. Su pendiente es la velocidad: una pendiente positiva indica movimiento en el sentido positivo; una negativa, en el sentido contrario; y una recta horizontal, reposo. Cuanto más inclinada es la recta, mayor es la rapidez. La posición en t = 0 se lee donde la recta corta el eje vertical.

**Relaciones:** x = x₀ + v·t · v = pendiente de la gráfica x–t

**Error frecuente:** Interpretar la gráfica x–t como el dibujo de la trayectoria

## Procedimientos

### CIN-MRU-P001 — Cómo resolver un problema de MRU

*Nivel:* básico · *Fuente:* Física esencial, pp. 99–105

1. Identifica que el movimiento es MRU: trayectoria recta y rapidez constante. 2. Haz un esquema con el móvil, el sentido del movimiento y los datos. 3. Verifica que las unidades sean coherentes; si hay km/h y segundos, convierte con 5/18. 4. Escribe d = v·t y despeja la incógnita. 5. Reemplaza los datos con sus unidades. 6. Comprueba que el resultado tenga sentido: por ejemplo, que el tiempo sea positivo y que la distancia sea razonable.

**Relaciones:** d = v·t

### CIN-MRU-P002 — Problemas de encuentro

*Nivel:* intermedio · *Fuente:* Física esencial, pp. 100–112

1. Verifica que los móviles se acercan en sentidos opuestos y que parten al mismo tiempo. 2. Identifica la separación inicial d y las rapideces. 3. Calcula t_e = d/(v_A + v_B). 4. Si piden dónde se encuentran, calcula lo que recorre uno de ellos: d_A = v_A·t_e. 5. Comprueba que d_A + d_B = d. Si uno parte antes, primero calcula cuánto avanzó solo y resta ese tramo de la separación. Si piden cuándo estarán separados una distancia x después de cruzarse, la separación total que deben cubrir es d + x.

**Relaciones:** t_e = d/(v_A + v_B)

**Error frecuente:** No restar el tramo que avanzó el móvil que partió antes

### CIN-MRU-P003 — Problemas de alcance

*Nivel:* intermedio · *Fuente:* Física esencial, pp. 100–112

1. Verifica que ambos van en el mismo sentido y que el perseguidor es más rápido. 2. Identifica la separación inicial d. 3. Calcula t_a = d/(v_A − v_B). 4. Si piden la distancia que recorre el perseguidor, calcula d_A = v_A·t_a y comprueba que d_A = d + v_B·t_a. 5. Si piden cuándo estarán separados una distancia x antes del alcance, la distancia que debe reducirse es d − x; si es después del alcance, es d + x.

**Relaciones:** t_a = d/(v_A − v_B)

**Error frecuente:** Sumar rapideces en lugar de restarlas

### CIN-MRU-P004 — Problemas con trenes, puentes, túneles y vehículos largos

*Nivel:* intermedio · *Fuente:* Física esencial, pp. 101–110

1. Elige un punto del cuerpo (por ejemplo, la parte delantera) y sigue solo ese punto. 2. Dibuja la posición inicial y la final de ese punto según lo que pide el problema. 3. Mide la distancia entre esas dos posiciones: longitud propia (pasar un poste), longitud del puente más la propia (cruzar completamente), longitud del túnel menos la propia (completamente dentro). 4. Si dos vehículos largos se cruzan o uno adelanta a otro, la distancia es la suma de sus longitudes más la separación inicial, y se usa la rapidez relativa (suma o diferencia). 5. Aplica d = v·t.

**Relaciones:** d = v·t · t = d_relativa / v_relativa

**Error frecuente:** Olvidar la longitud del propio vehículo

### CIN-MRU-P005 — Recorrido y distancia en trayectorias por tramos

*Nivel:* básico · *Fuente:* Física esencial, pp. 93–95, 104–105

1. Dibuja la trayectoria tramo por tramo con sus longitudes. 2. El recorrido es la suma de las longitudes de todos los tramos; si un tramo es un arco de circunferencia, su longitud es la fracción de 2πR que corresponde (un cuarto de vuelta mide 2πR/4). 3. Para la distancia, une con un segmento el punto de partida y el de llegada. 4. Si ese segmento forma un triángulo rectángulo con los tramos, usa el teorema de Pitágoras; aprovecha los triángulos notables (3-4-5, 37° y 53°). 5. Comprueba que e ≥ d.

**Relaciones:** e = Σ tramos · d = √(a² + b²)

**Error frecuente:** Sumar los tramos para hallar la distancia

### CIN-MRU-P006 — Problemas de eco y sonido

*Nivel:* intermedio · *Fuente:* Física esencial, pp. 116–121

1. Identifica que el sonido viaja con rapidez constante; si no se indica otro valor, se usa 340 m/s en el aire. 2. En un eco, el sonido va hasta el obstáculo y regresa, por lo que recorre el doble de la distancia: 2d = 340·t. 3. Si la fuente del sonido se mueve (por ejemplo, un auto que toca la bocina mientras avanza), dibuja dónde está el móvil cuando emite y cuando escucha: la suma o diferencia de lo que recorren el sonido y el móvil es el doble de la distancia a la pared, según el caso. 4. Plantea la ecuación y resuelve.

**Relaciones:** eco con fuente en reposo: 2d = v_sonido·t

**Error frecuente:** Olvidar que el sonido recorre ida y vuelta en un eco

### CIN-MRU-P007 — Mismo recorrido con rapideces distintas

*Nivel:* intermedio · *Fuente:* Física esencial, pp. 101

Cuando un móvil recorre la misma distancia con dos rapideces diferentes y se conoce la diferencia de tiempos (llega antes o después), se iguala la distancia en ambos casos: v₁·t = v₂·(t ± Δt). 1. Llama t al tiempo de uno de los casos. 2. Expresa el tiempo del otro caso sumando o restando la diferencia. 3. Iguala las distancias y despeja t. 4. Calcula la distancia o la rapidez pedida. Verifica que el caso más rápido sea el que emplea menos tiempo.

**Relaciones:** v₁·t₁ = v₂·t₂

**Error frecuente:** Asignar más tiempo al caso más rápido

### CIN-MRU-P008 — Moverse sobre algo que también se mueve: corriente, escalera mecánica

*Nivel:* intermedio · *Fuente:* Síntesis propia del equipo de investigación, pp. —

Si un móvil se desplaza sobre un medio que también se mueve en la misma recta (un bote en un río, una persona sobre una escalera mecánica), su rapidez respecto del suelo es la suma de ambas en el mismo sentido y la diferencia en sentidos opuestos. 1. Identifica la rapidez propia del móvil y la del medio. 2. A favor: v_propia + v_medio; en contra: v_propia − v_medio. 3. Aplica d = v·t en cada caso. 4. Si comparan situaciones (quedarse parado en la escalera en marcha, caminar sobre ella detenida o en marcha), calcula cada tiempo por separado y luego réstalos.

**Relaciones:** v(a favor) = v_propia + v_medio · v(en contra) = v_propia − v_medio · t = d / v

**Error frecuente:** Sumar las rapideces cuando el móvil va en contra del medio

## Ejemplos resueltos

### CIN-MRU-E001 — Encuentro de dos ciclistas

*Nivel:* intermedio · *Fuente:* Física esencial, pp. 100

**Problema:** Dos ciclistas están separados 360 m en una pista recta y parten al mismo tiempo, uno hacia el otro, con rapideces constantes de 8 m/s y 4 m/s. ¿Después de cuánto tiempo se encuentran y a qué distancia del punto de partida del más rápido?

1. Los ciclistas se acercan en sentidos opuestos: es un problema de tiempo de encuentro.
2. t_e = d/(v_A + v_B) = 360/(8 + 4) = 360/12 = 30 s.
3. El más rápido recorre d_A = v_A·t_e = 8 × 30 = 240 m.

**Respuesta:** Se encuentran a los 30 s, a 240 m del punto de partida del ciclista más rápido.

**Comprobación:** El otro recorre 4 × 30 = 120 m, y 240 + 120 = 360 m, que es la separación inicial.

### CIN-MRU-E002 — Patrullero que alcanza a un auto

*Nivel:* intermedio · *Fuente:* Física esencial, pp. 100–101

**Problema:** Un auto avanza por una carretera recta con rapidez constante de 15 m/s. Un patrullero que está 200 m detrás sale en su persecución con rapidez constante de 25 m/s, en el mismo sentido. ¿Cuánto tarda en alcanzarlo y qué distancia recorre el patrullero hasta ese momento?

1. Ambos van en el mismo sentido y el de atrás es más rápido: es un problema de tiempo de alcance.
2. t_a = d/(v_A − v_B) = 200/(25 − 15) = 200/10 = 20 s.
3. El patrullero recorre d_A = 25 × 20 = 500 m.

**Respuesta:** Lo alcanza a los 20 s, después de recorrer 500 m.

**Comprobación:** El auto avanza 15 × 20 = 300 m; 200 m de ventaja + 300 m = 500 m, lo mismo que recorre el patrullero.

### CIN-MRU-E003 — Tren que atraviesa un túnel

*Nivel:* intermedio · *Fuente:* Física esencial, pp. 101–102

**Problema:** Un tren de 150 m de longitud avanza con rapidez constante de 15 m/s y atraviesa un túnel de 600 m. ¿Cuánto tarda en cruzarlo completamente y durante cuánto tiempo está completamente dentro del túnel?

1. Se sigue la parte delantera del tren.
2. Para cruzarlo completamente, la parte delantera recorre la longitud del túnel más la del tren: 600 + 150 = 750 m; t = 750/15 = 50 s.
3. Para estar completamente dentro, se usa la longitud del túnel menos la del tren: 600 − 150 = 450 m; t = 450/15 = 30 s.

**Respuesta:** Tarda 50 s en cruzarlo completamente y permanece 30 s completamente dentro.

**Comprobación:** El tiempo completamente dentro debe ser menor que el tiempo total de cruce: 30 s < 50 s.

### CIN-MRU-E004 — Eco frente a una montaña

*Nivel:* básico · *Fuente:* Física esencial, pp. 116–121

**Problema:** Una persona, quieta frente a una montaña, da un grito y escucha el eco 4 s después. Si el sonido viaja a 340 m/s, ¿a qué distancia está la montaña?

1. El sonido va hasta la montaña y regresa, así que recorre el doble de la distancia: 2d.
2. 2d = 340 × 4 = 1360 m.
3. d = 1360/2 = 680 m.

**Respuesta:** La montaña está a 680 m.

**Comprobación:** El sonido tarda 2 s en llegar a la montaña (680/340) y 2 s en volver: 4 s en total.

**Error frecuente:** Calcular d = 340 × 4 sin dividir entre dos

### CIN-MRU-E005 — Llegar antes yendo más rápido

*Nivel:* intermedio · *Fuente:* Física esencial, pp. 101

**Problema:** Un auto viaja entre dos ciudades con rapidez constante de 60 km/h. Si viajara a 90 km/h, llegaría 1 h antes. ¿Qué distancia separa a las ciudades?

1. La distancia es la misma en ambos casos. Sea t el tiempo a 60 km/h; a 90 km/h el tiempo es t − 1.
2. 60·t = 90·(t − 1) → 60t = 90t − 90 → 30t = 90 → t = 3 h.
3. d = 60 × 3 = 180 km.

**Respuesta:** Las ciudades están separadas 180 km.

**Comprobación:** A 90 km/h tardaría 180/90 = 2 h, que es 1 h menos que 3 h.

### CIN-MRU-E006 — Ida y vuelta: recorrido y distancia

*Nivel:* básico · *Fuente:* Física: principios con aplicaciones, pp. 20–23; Física esencial, pp. 93–95

**Problema:** Una persona camina 120 m hacia el este y luego 70 m hacia el oeste, en un tiempo total de 50 s. Halle el recorrido, la distancia, la rapidez media y el módulo de la velocidad media.

1. Recorrido: e = 120 + 70 = 190 m.
2. Distancia (módulo del desplazamiento): termina 120 − 70 = 50 m al este del punto de partida; d = 50 m.
3. Rapidez media = e/Δt = 190/50 = 3,8 m/s.
4. Módulo de la velocidad media = d/Δt = 50/50 = 1 m/s, dirigida al este.

**Respuesta:** e = 190 m; d = 50 m; rapidez media = 3,8 m/s; velocidad media = 1 m/s hacia el este.

**Comprobación:** Se cumple e ≥ d y, por eso, la rapidez media es mayor que el módulo de la velocidad media.

### CIN-MRU-E007 — Rapidez media con tiempos desiguales

*Nivel:* intermedio · *Fuente:* Física: principios con aplicaciones, pp. 21–23

**Problema:** Un móvil avanza 20 s con rapidez constante de 3 m/s y luego 10 s con rapidez constante de 6 m/s, siempre en el mismo sentido. Determine su rapidez media.

1. Primer tramo: 3 × 20 = 60 m. Segundo tramo: 6 × 10 = 60 m.
2. Recorrido total: 120 m. Tiempo total: 30 s.
3. Rapidez media = 120/30 = 4 m/s.

**Respuesta:** La rapidez media es 4 m/s.

**Comprobación:** No es (3 + 6)/2 = 4,5 m/s, porque los tramos duran tiempos distintos.

**Error frecuente:** Promediar 3 y 6 m/s

# MRUV

## Teoría

### CIN-MRUV-T001 — Aceleración

*Nivel:* básico · *Fuente:* Física esencial, pp. 126–127; Física: principios con aplicaciones, pp. 23–24

La aceleración es una magnitud vectorial que indica qué tan rápido cambia la velocidad de un móvil. Se calcula como el cambio de velocidad dividido entre el intervalo de tiempo en que ocurre: a⃗ = (v⃗_f − v⃗₀)/Δt. Su unidad en el SI es m/s². Una aceleración de 8 m/s² en la misma dirección del movimiento significa que la rapidez aumenta 8 m/s cada segundo. Un móvil acelera cuando cambia el módulo de su velocidad, su dirección o ambos.

**Relaciones:** a⃗ = Δv⃗/Δt = (v⃗_f − v⃗₀)/Δt · unidad: m/s²

**Error frecuente:** Pensar que solo hay aceleración cuando la rapidez aumenta

### CIN-MRUV-T002 — Cambio de velocidad cuando cambia la dirección

*Nivel:* intermedio · *Fuente:* Física esencial, pp. 128–130

El cambio de velocidad es una resta de vectores, no de rapideces. En una recta se trabaja con signos: si una pelota llega a una pared con 6 m/s y rebota con 4 m/s, tomando como positivo el sentido de llegada, v₀ = +6 m/s y v_f = −4 m/s, así que Δv = −4 − 6 = −10 m/s, y el módulo del cambio es 10 m/s, no 2 m/s. Si las velocidades no son paralelas, el cambio se obtiene gráficamente, por ejemplo con el teorema de Pitágoras. La aceleración tiene la misma dirección que el cambio de velocidad.

**Relaciones:** Δv⃗ = v⃗_f − v⃗₀ (con signos en una recta)

**Error frecuente:** Restar las rapideces cuando el móvil invierte su sentido

### CIN-MRUV-T003 — Movimiento acelerado y desacelerado

*Nivel:* básico · *Fuente:* Física esencial, pp. 129–130; Física: principios con aplicaciones, pp. 23–24

En un movimiento rectilíneo, la velocidad y la aceleración son paralelas. Si tienen la misma dirección, la rapidez aumenta: el movimiento es acelerado. Si tienen direcciones opuestas, la rapidez disminuye: el movimiento es desacelerado. El signo de la aceleración por sí solo no indica si el móvil frena: depende de cómo se compare con el sentido de la velocidad. Un móvil que frena también tiene aceleración.

**Error frecuente:** Llamar desaceleración a toda aceleración negativa · Creer que un móvil que frena no tiene aceleración

### CIN-MRUV-T004 — Velocidad nula con aceleración no nula

*Nivel:* intermedio · *Fuente:* Física: principios con aplicaciones, pp. 24–25

Un móvil puede tener velocidad cero en un instante y, aun así, aceleración distinta de cero. Ocurre cuando invierte su sentido de movimiento: por ejemplo, un cuerpo que sube por una rampa se detiene un instante y empieza a bajar, sin que su aceleración se anule. Al revés, un móvil puede tener velocidad grande y aceleración cero, como en el MRU. Velocidad y aceleración describen aspectos distintos del movimiento.

**Error frecuente:** Concluir que a = 0 porque v = 0 en un instante

### CIN-MRUV-T005 — Movimiento rectilíneo uniformemente variado (MRUV) y sus características

*Nivel:* básico · *Fuente:* Física esencial, pp. 131–133; Física: principios con aplicaciones, pp. 26–27

El movimiento rectilíneo uniformemente variado (MRUV) es el que realiza un móvil con trayectoria rectilínea y aceleración constante en módulo y dirección. Sus características son: en intervalos de tiempo iguales, los cambios de velocidad son iguales; el cambio de velocidad es proporcional al tiempo; y, en intervalos de tiempo iguales, las distancias recorridas son diferentes, mayores cada segundo si acelera y menores si desacelera. Si el móvil cambia de régimen, cada tramo se analiza por separado.

**Relaciones:** a = Δv/Δt = constante

**Condiciones:** Trayectoria rectilínea y aceleración constante en el tramo estudiado

**Error frecuente:** Aplicar las ecuaciones del MRUV en un tramo donde la aceleración cambia

### CIN-MRUV-T006 — Ecuaciones del MRUV

*Nivel:* básico · *Fuente:* Física esencial, pp. 134; Física: principios con aplicaciones, pp. 26–27

El MRUV se describe con cuatro ecuaciones escalares que relacionan cinco variables: rapidez inicial v₀, rapidez final v_f, distancia d, módulo de la aceleración a y tiempo t. Se usa el signo + cuando la rapidez aumenta y el signo − cuando disminuye; en la cuarta ecuación no aparece la aceleración, por lo que no lleva signo. Cada ecuación omite una variable, lo que permite elegir la adecuada según los datos.

**Relaciones:** v_f = v₀ ± a·t · v_f² = v₀² ± 2·a·d · d = v₀·t ± ½·a·t² · d = ((v₀ + v_f)/2)·t

**Condiciones:** Aceleración constante; + si la rapidez aumenta, − si disminuye

**Error frecuente:** Usar el signo − porque el móvil va hacia la izquierda, cuando el signo depende de si la rapidez aumenta o disminuye

### CIN-MRUV-T007 — Rapidez media en el MRUV

*Nivel:* intermedio · *Fuente:* Física esencial, pp. 134–136; Física: principios con aplicaciones, pp. 26–27

Cuando la aceleración es constante, la rapidez media en un intervalo es el promedio de la rapidez inicial y la final: (v₀ + v_f)/2. Multiplicada por el tiempo, da la distancia recorrida, que es la cuarta ecuación del MRUV. Esta propiedad solo es válida si la aceleración es constante en todo el intervalo.

**Relaciones:** v_media = (v₀ + v_f)/2 · d = ((v₀ + v_f)/2)·t

**Condiciones:** Aceleración constante

### CIN-MRUV-T008 — Propiedades del MRUV desde el reposo: rapidez y primer segundo

*Nivel:* intermedio · *Fuente:* Física esencial, pp. 136–137

Si un móvil parte del reposo con aceleración constante a, su rapidez es proporcional al tiempo: al cabo de 1 s es a, al cabo de 2 s es 2a, y en general v = a·t. Además, la distancia que recorre en el primer segundo es numéricamente igual a la mitad de su aceleración: d = a/2. Por ejemplo, con a = 8 m/s², en el primer segundo recorre 4 m.

**Relaciones:** v = a·t (desde el reposo) · distancia en el primer segundo = a/2

**Condiciones:** Parte del reposo

### CIN-MRUV-T009 — Números de Galileo

*Nivel:* intermedio · *Fuente:* Física esencial, pp. 138

Cuando un móvil parte del reposo con aceleración constante, las distancias que recorre en segundos consecutivos están en la relación de los números impares 1, 3, 5, 7…: en el primer segundo recorre a/2, en el segundo 3·(a/2), en el tercero 5·(a/2), y así sucesivamente. Estos números se llaman números de Galileo. La propiedad se aplica a intervalos iguales consecutivos contados desde el reposo.

**Relaciones:** distancias en segundos consecutivos: 1·(a/2), 3·(a/2), 5·(a/2), …

**Condiciones:** Parte del reposo; intervalos de 1 s consecutivos

**Error frecuente:** Aplicar los números de Galileo cuando el móvil no parte del reposo

### CIN-MRUV-T010 — Últimos segundos antes de detenerse

*Nivel:* intermedio · *Fuente:* Física esencial, pp. 139

Cuando un móvil desacelera uniformemente hasta detenerse, en el último segundo de su movimiento recorre una distancia numéricamente igual a la mitad del módulo de su aceleración (a/2); en el penúltimo segundo, 3·(a/2); en el antepenúltimo, 5·(a/2). Es la misma relación de Galileo, leída de atrás hacia adelante, porque el movimiento de frenado es simétrico a un arranque desde el reposo.

**Relaciones:** último segundo: a/2 · penúltimo: 3·(a/2) · antepenúltimo: 5·(a/2)

**Condiciones:** Desacelera hasta detenerse

### CIN-MRUV-T011 — Distancias en segundos consecutivos

*Nivel:* intermedio · *Fuente:* Física esencial, pp. 139–140

En un MRUV, las distancias recorridas en segundos consecutivos forman una progresión aritmética: si la rapidez aumenta, cada segundo recorre a metros más que en el segundo anterior; si disminuye, cada segundo recorre a metros menos. Esta propiedad vale aunque el móvil no parta del reposo, siempre que los intervalos sean de 1 s y consecutivos.

**Relaciones:** d, d + a, d + 2a, … (acelerado) · d, d − a, d − 2a, … (desacelerado)

### CIN-MRUV-T012 — Distancia recorrida en el enésimo segundo

*Nivel:* avanzado · *Fuente:* Física esencial, pp. 140–141

La distancia que recorre un móvil en MRUV durante el enésimo segundo de su movimiento (por ejemplo, el noveno segundo, entre t = 8 s y t = 9 s) se calcula con d_n = v₀ ± (2n − 1)·(a/2), con + si acelera y − si desacelera. Si parte del reposo, se reduce a d_n = (2n − 1)·(a/2), que reproduce los números de Galileo.

**Relaciones:** d_n = v₀ ± (2n − 1)·(a/2) · desde el reposo: d_n = (2n − 1)·(a/2)

**Error frecuente:** Confundir la distancia en el enésimo segundo con la distancia total en n segundos

### CIN-MRUV-T013 — Tiempo de reacción y distancia de frenado

*Nivel:* intermedio · *Fuente:* Física: principios con aplicaciones, pp. 29–30

La distancia total que necesita un vehículo para detenerse tiene dos partes. Durante el tiempo de reacción del conductor, el vehículo mantiene su rapidez y avanza en MRU. Luego frena con desaceleración constante hasta detenerse, en MRUV. La distancia total es la suma de ambas, y la rapidez al empezar a frenar es la misma que tenía durante la reacción.

**Relaciones:** d_total = v₀·t_reacción + v₀²/(2a)

**Condiciones:** Rapidez constante durante la reacción; frenado uniforme hasta detenerse

**Error frecuente:** Olvidar la distancia recorrida durante el tiempo de reacción

### CIN-MRUV-T014 — Gráfica velocidad–tiempo

*Nivel:* intermedio · *Fuente:* Física: principios con aplicaciones, pp. 36–37

En una gráfica velocidad–tiempo, la pendiente de la recta es la aceleración: una recta inclinada indica MRUV y una recta horizontal, MRU. El área entre la gráfica y el eje del tiempo da el desplazamiento; las regiones por debajo del eje corresponden a desplazamiento en sentido contrario. El recorrido se obtiene sumando las áreas sin signo, separando los tramos donde la velocidad cambia de sentido.

**Relaciones:** a = pendiente de la gráfica v–t · desplazamiento = área con signo bajo v–t · recorrido = suma de áreas sin signo

**Error frecuente:** Deducir el signo de la aceleración a partir del signo de la velocidad · Confundir el área con signo (desplazamiento) con el recorrido

### CIN-MRUV-T015 — Gráficas posición–tiempo y aceleración–tiempo en el MRUV

*Nivel:* intermedio · *Fuente:* Física: principios con aplicaciones, pp. 23–24, 36–37

En el MRUV, la gráfica posición–tiempo es una curva (parábola); la pendiente de su tangente en cada instante es la velocidad instantánea, y cambia con el tiempo. La gráfica aceleración–tiempo es una recta horizontal, porque la aceleración es constante; el área bajo ella en un intervalo es el cambio de velocidad en ese intervalo.

**Relaciones:** v = pendiente de la tangente en x–t · Δv = área bajo a–t

### CIN-MRUV-T016 — Ecuaciones de segundo grado en el tiempo

*Nivel:* avanzado · *Fuente:* Física: principios con aplicaciones, pp. 28–30

Al despejar el tiempo de d = v₀·t ± ½·a·t² se obtiene una ecuación de segundo grado con dos soluciones. Cada solución debe interpretarse físicamente: un tiempo negativo se descarta porque es anterior al inicio del movimiento; dos tiempos positivos pueden ser válidos si el móvil pasa dos veces por la misma posición, por ejemplo al ir y regresar.

**Error frecuente:** Tomar una raíz sin verificar si pertenece al intervalo del movimiento · Descartar una segunda raíz positiva sin interpretarla

## Procedimientos

### CIN-MRUV-P001 — Cómo elegir la ecuación del MRUV

*Nivel:* básico · *Fuente:* Física esencial, pp. 134–135

1. Anota las cinco variables del MRUV: v₀, v_f, a, t y d. 2. Marca las tres que conoces y la que te piden. 3. La variable que no aparece en el problema indica qué ecuación usar: si no interviene d, usa v_f = v₀ ± a·t; si no interviene t, usa v_f² = v₀² ± 2·a·d; si no interviene v_f, usa d = v₀·t ± ½·a·t²; si no interviene a, usa d = ((v₀ + v_f)/2)·t. 4. Elige el signo: + si la rapidez aumenta y − si disminuye.

**Relaciones:** v_f = v₀ ± a·t · v_f² = v₀² ± 2·a·d · d = v₀·t ± ½·a·t² · d = ((v₀ + v_f)/2)·t

### CIN-MRUV-P002 — Cómo resolver un problema de MRUV

*Nivel:* básico · *Fuente:* Física esencial, pp. 134–146

1. Verifica que la trayectoria es recta y la aceleración constante. 2. Dibuja el móvil con v₀, v_f, a y d. 3. Convierte las unidades (km/h a m/s con 5/18). 4. Identifica si la rapidez aumenta o disminuye para elegir el signo. 5. Elige la ecuación con la variable faltante. 6. Reemplaza y resuelve. 7. Comprueba con otra ecuación del MRUV o con la rapidez media. Si "parte del reposo", v₀ = 0; si "se detiene", v_f = 0.

**Error frecuente:** Olvidar que "parte del reposo" significa v₀ = 0 y "se detiene" significa v_f = 0

### CIN-MRUV-P003 — Problemas con las propiedades del MRUV

*Nivel:* intermedio · *Fuente:* Física esencial, pp. 136–141

1. Si el móvil parte del reposo y te dan distancias en segundos consecutivos o en el primer segundo, usa los números de Galileo: a/2, 3a/2, 5a/2… 2. Si frena hasta detenerse y hablan del último o penúltimo segundo, usa la misma relación de atrás hacia adelante. 3. Si no parte del reposo, usa que en segundos consecutivos las distancias cambian en a, o la fórmula del enésimo segundo d_n = v₀ ± (2n − 1)·(a/2). 4. Despeja la aceleración y luego calcula lo que piden.

**Relaciones:** d_n = v₀ ± (2n − 1)·(a/2)

**Error frecuente:** Usar números de Galileo sin que el móvil parta del reposo

### CIN-MRUV-P004 — Encuentro y alcance cuando hay MRUV

*Nivel:* avanzado · *Fuente:* Física esencial, pp. 144–156

1. Dibuja ambos móviles con su posición inicial, su sentido y su tipo de movimiento (MRU o MRUV). 2. Llama t al tiempo común hasta el encuentro o alcance. 3. Escribe la distancia que recorre cada uno en ese tiempo: d = v·t para el que va en MRU y d = v₀·t ± ½·a·t² para el que va en MRUV. 4. Si se acercan en sentidos opuestos, la suma de distancias es la separación inicial; si uno alcanza al otro, la distancia del perseguidor es la separación más la del perseguido. 5. Resuelve la ecuación de segundo grado y descarta los tiempos negativos.

**Error frecuente:** Usar t_e = d/(v_A + v_B) cuando alguno de los móviles acelera

### CIN-MRUV-P005 — Aceleración cuando el móvil invierte su sentido

*Nivel:* intermedio · *Fuente:* Física esencial, pp. 128–130, 144–145

1. Elige un sentido positivo. 2. Asigna signo a la velocidad inicial y a la final según su sentido: si el móvil rebota o regresa, tendrán signos opuestos. 3. Calcula Δv = v_f − v₀ con signos; su módulo es la suma de las rapideces. 4. Divide entre el tiempo para obtener la aceleración media. 5. Interpreta el signo del resultado como la dirección de la aceleración.

**Relaciones:** a = (v_f − v₀)/Δt (con signos)

**Error frecuente:** Restar rapideces: |Δv| = 6 − 4 = 2 m/s en vez de 10 m/s

### CIN-MRUV-P006 — Movimientos por tramos

*Nivel:* intermedio · *Fuente:* Física: principios con aplicaciones, pp. 29–30; Física esencial, pp. 144–156

1. Divide el movimiento en tramos donde el tipo de movimiento no cambia (por ejemplo, MRU durante la reacción y MRUV durante el frenado). 2. Resuelve cada tramo con sus propias ecuaciones. 3. Enlaza los tramos: la rapidez final de un tramo es la rapidez inicial del siguiente, y los tiempos y distancias se suman. 4. Comprueba que el resultado total sea coherente.

**Error frecuente:** Usar una sola ecuación de MRUV para todo el recorrido cuando la aceleración cambia

### CIN-MRUV-P007 — Cómo leer una gráfica velocidad–tiempo

*Nivel:* intermedio · *Fuente:* Física: principios con aplicaciones, pp. 36–38

1. Identifica en qué tramos la gráfica es horizontal (MRU), inclinada hacia arriba (rapidez que aumenta si v > 0) o hacia abajo. 2. Calcula la aceleración de cada tramo con la pendiente: cambio de velocidad entre cambio de tiempo. 3. Para el desplazamiento, calcula las áreas (rectángulos y triángulos) con su signo. 4. Para el recorrido, suma las áreas sin signo; si la gráfica cruza el eje del tiempo, primero ubica el instante en que v = 0.

**Error frecuente:** Olvidar dividir el área en el punto donde la gráfica cruza el eje

## Ejemplos resueltos

### CIN-MRUV-E001 — Aceleración y distancia de un auto

*Nivel:* básico · *Fuente:* Física esencial, pp. 134–136

**Problema:** Un auto que viaja en línea recta aumenta uniformemente su rapidez de 10 m/s a 30 m/s en 5 s. Determine su aceleración y la distancia que recorre en ese intervalo.

1. La rapidez aumenta uniformemente: es un MRUV acelerado.
2. a = (v_f − v₀)/t = (30 − 10)/5 = 4 m/s².
3. Como se conocen v₀, v_f y t, se usa d = ((v₀ + v_f)/2)·t = ((10 + 30)/2) × 5 = 100 m.

**Respuesta:** a = 4 m/s²; d = 100 m.

**Comprobación:** Con d = v₀·t + ½·a·t² = 10 × 5 + ½ × 4 × 25 = 50 + 50 = 100 m.

### CIN-MRUV-E002 — Frenado hasta detenerse

*Nivel:* básico · *Fuente:* Física esencial, pp. 134–136

**Problema:** Un auto que viaja a 20 m/s frena con desaceleración constante de 4 m/s² hasta detenerse. ¿Cuánto tiempo tarda en detenerse y qué distancia recorre mientras frena?

1. La rapidez disminuye: se usa el signo −. Al detenerse, v_f = 0.
2. Tiempo: v_f = v₀ − a·t → 0 = 20 − 4t → t = 5 s.
3. Distancia: v_f² = v₀² − 2·a·d → 0 = 400 − 8d → d = 50 m.

**Respuesta:** Tarda 5 s y recorre 50 m.

**Comprobación:** Rapidez media (20 + 0)/2 = 10 m/s; 10 × 5 = 50 m.

### CIN-MRUV-E003 — Números de Galileo

*Nivel:* intermedio · *Fuente:* Física esencial, pp. 138

**Problema:** Un móvil parte del reposo con aceleración constante y en el tercer segundo de su movimiento recorre 15 m. Determine su aceleración y la distancia que recorre en el primer segundo.

1. Parte del reposo: las distancias en segundos consecutivos son a/2, 3a/2, 5a/2…
2. En el tercer segundo: 5·(a/2) = 15 → a/2 = 3 → a = 6 m/s².
3. En el primer segundo recorre a/2 = 3 m.

**Respuesta:** a = 6 m/s²; en el primer segundo recorre 3 m.

**Comprobación:** Distancia en 3 s: ½ × 6 × 9 = 27 m; en 2 s: ½ × 6 × 4 = 12 m; 27 − 12 = 15 m en el tercer segundo.

### CIN-MRUV-E004 — Distancia en el enésimo segundo

*Nivel:* avanzado · *Fuente:* Física esencial, pp. 140–141

**Problema:** Un móvil en MRUV tiene una rapidez inicial de 4 m/s y acelera a razón de 2 m/s². ¿Qué distancia recorre durante el quinto segundo de su movimiento?

1. La rapidez aumenta: d_n = v₀ + (2n − 1)·(a/2).
2. Con n = 5: d₅ = 4 + (2 × 5 − 1) × (2/2) = 4 + 9 = 13 m.

**Respuesta:** Durante el quinto segundo recorre 13 m.

**Comprobación:** En 5 s: 4 × 5 + ½ × 2 × 25 = 45 m; en 4 s: 4 × 4 + ½ × 2 × 16 = 32 m; 45 − 32 = 13 m.

**Error frecuente:** Calcular la distancia total en 5 s en lugar de la del quinto segundo

### CIN-MRUV-E005 — Pelota que rebota en una pared

*Nivel:* intermedio · *Fuente:* Física esencial, pp. 128–130, 144–145

**Problema:** Una pelota llega a una pared con rapidez de 8 m/s y rebota en sentido opuesto con 6 m/s. Si el contacto dura 0,2 s, ¿cuál es el módulo de la aceleración media durante el choque?

1. Se toma como positivo el sentido de llegada: v₀ = +8 m/s y v_f = −6 m/s.
2. Δv = v_f − v₀ = −6 − 8 = −14 m/s; su módulo es 14 m/s.
3. |a| = 14/0,2 = 70 m/s².

**Respuesta:** El módulo de la aceleración media es 70 m/s².

**Comprobación:** Si se restaran las rapideces (8 − 6 = 2 m/s) se obtendría 10 m/s², que es incorrecto porque la pelota invierte su sentido.

### CIN-MRUV-E006 — Auto que alcanza a un camión

*Nivel:* avanzado · *Fuente:* Física esencial, pp. 144–156

**Problema:** Un auto está detenido en un semáforo. Cuando cambia a verde, arranca con aceleración constante de 2 m/s² en el mismo instante en que un camión pasa a su lado con rapidez constante de 10 m/s, en el mismo sentido. ¿Después de cuánto tiempo y a qué distancia del semáforo el auto alcanza al camión?

1. Ambos parten del semáforo en el mismo instante; al alcanzarse han recorrido la misma distancia.
2. Camión (MRU): d = 10·t. Auto (MRUV desde el reposo): d = ½ × 2 × t² = t².
3. t² = 10·t → t(t − 10) = 0 → t = 0 (el instante inicial) o t = 10 s.
4. d = 10 × 10 = 100 m.

**Respuesta:** Lo alcanza a los 10 s, a 100 m del semáforo.

**Comprobación:** El auto, en 10 s, recorre ½ × 2 × 100 = 100 m, igual que el camión. En ese instante el auto va a 20 m/s.

### CIN-MRUV-E007 — Reacción y frenado

*Nivel:* intermedio · *Fuente:* Física: principios con aplicaciones, pp. 29–30

**Problema:** Un conductor viaja a 20 m/s. Ve un obstáculo, reacciona durante 0,8 s y después frena con desaceleración constante de 5 m/s². Halle la distancia total que recorre hasta detenerse.

1. Durante la reacción mantiene su rapidez (MRU): d_r = 20 × 0,8 = 16 m.
2. Durante el frenado (MRUV, rapidez que disminuye): 0 = 20² − 2 × 5 × d_f → d_f = 400/10 = 40 m.
3. Distancia total = 16 + 40 = 56 m.

**Respuesta:** Recorre 56 m hasta detenerse.

**Comprobación:** El frenado dura 20/5 = 4 s con rapidez media de 10 m/s: 10 × 4 = 40 m.

### CIN-MRUV-E008 — Desplazamiento y recorrido en una gráfica v–t

*Nivel:* avanzado · *Fuente:* Física: principios con aplicaciones, pp. 36–37

**Problema:** La velocidad de un móvil que se mueve en línea recta disminuye uniformemente de +4 m/s en t = 0 a −2 m/s en t = 6 s. Calcule el recorrido y la distancia (módulo del desplazamiento) en ese intervalo.

1. La aceleración es (−2 − 4)/6 = −1 m/s², así que la velocidad se anula en t = 4 s.
2. De 0 a 4 s el área es positiva: ½ × 4 × 4 = 8 m.
3. De 4 a 6 s el área es negativa: ½ × 2 × 2 = 2 m, en sentido contrario.
4. Desplazamiento = 8 − 2 = +6 m, de modo que la distancia es 6 m. Recorrido = 8 + 2 = 10 m.

**Respuesta:** Recorrido = 10 m; distancia = 6 m.

**Comprobación:** Se cumple e ≥ d: el móvil avanzó 8 m, regresó 2 m y terminó a 6 m de su posición inicial.

# MVCL

## Teoría

### CIN-MVCL-T001 — Caída libre

*Nivel:* básico · *Fuente:* Física esencial, pp. 166–168; Física: principios con aplicaciones, pp. 31–32

Un cuerpo está en caída libre cuando la única influencia sobre su movimiento es la atracción de la gravedad, es decir, cuando se desprecia la resistencia del aire. Aristóteles sostenía que los cuerpos pesados caen más rápido; Galileo mostró que, en ausencia de aire, todos los cuerpos soltados desde la misma altura caen al mismo tiempo, sin importar su masa ni su forma. En el aire, una hoja de papel cae más lento que una piedra solo por la resistencia del aire. Un cuerpo en caída libre puede describir una trayectoria rectilínea vertical o una parabólica.

**Condiciones:** Se desprecia la resistencia del aire

**Error frecuente:** Creer que los cuerpos más pesados caen más rápido en caída libre

### CIN-MVCL-T002 — Aceleración de la gravedad

*Nivel:* básico · *Fuente:* Física esencial, pp. 169–170; Física: principios con aplicaciones, pp. 31–32

En caída libre, todo cuerpo cerca de la superficie terrestre tiene una aceleración constante dirigida verticalmente hacia abajo, llamada aceleración de la gravedad (g). Su valor medido es aproximadamente 9,8 m/s²; en los problemas se usa g = 10 m/s², salvo que el enunciado indique otro valor. Con g = 10 m/s², la rapidez de un cuerpo que baja aumenta 10 m/s cada segundo, y la de uno que sube disminuye 10 m/s cada segundo.

**Relaciones:** g = 10 m/s² (valor práctico) · g ≈ 9,8 m/s² (valor medido)

**Error frecuente:** Pensar que la aceleración cambia de sentido cuando el cuerpo sube

### CIN-MVCL-T003 — Movimiento vertical de caída libre (MVCL)

*Nivel:* básico · *Fuente:* Física esencial, pp. 169, 174

El movimiento vertical de caída libre (MVCL) es el que realiza un cuerpo en caída libre con trayectoria rectilínea vertical: un cuerpo que se suelta, se lanza hacia abajo o se lanza hacia arriba. Como la trayectoria es recta y la aceleración es constante, el MVCL es un caso particular del MRUV, con la aceleración a reemplazada por g y la distancia d reemplazada por la altura h.

**Condiciones:** Trayectoria vertical; se desprecia el aire

### CIN-MVCL-T004 — Soltar y lanzar

*Nivel:* básico · *Fuente:* Física esencial, pp. 170–175; Física: principios con aplicaciones, pp. 32–33

Soltar o dejar caer un cuerpo significa que su rapidez inicial es cero (v₀ = 0). Lanzar hacia abajo significa que parte con una rapidez inicial distinta de cero, dirigida hacia abajo. Lanzar hacia arriba significa que parte con rapidez inicial hacia arriba: sube cada vez más lento, se detiene un instante en la altura máxima y luego baja. En los tres casos la aceleración es la misma: g hacia abajo.

**Error frecuente:** Asignar v₀ = 0 a un cuerpo lanzado hacia abajo

### CIN-MVCL-T005 — Altura máxima: velocidad cero, aceleración g

*Nivel:* intermedio · *Fuente:* Física esencial, pp. 171; Física: principios con aplicaciones, pp. 33–35

Cuando un cuerpo lanzado verticalmente hacia arriba alcanza su altura máxima, su velocidad es cero en ese instante, pero su aceleración sigue siendo g hacia abajo. Por eso no se queda detenido: inmediatamente empieza a bajar.

**Error frecuente:** Afirmar que en la altura máxima la aceleración es cero

### CIN-MVCL-T006 — Simetría de la subida y la bajada

*Nivel:* intermedio · *Fuente:* Física esencial, pp. 170–171; Física: principios con aplicaciones, pp. 33–35

En un MVCL, para un mismo nivel horizontal, la rapidez con que el cuerpo pasa subiendo es igual a la rapidez con que pasa bajando, y el tiempo que tarda en subir desde ese nivel hasta la altura máxima es igual al tiempo que tarda en bajar hasta el mismo nivel. Si el cuerpo regresa al punto de lanzamiento, el tiempo de vuelo es el doble del tiempo de subida y llega con la misma rapidez con que fue lanzado.

**Relaciones:** v_subida = v_bajada (mismo nivel) · t_s = t_b · t_vuelo = t_s + t_b = 2·t_s

**Condiciones:** Sin resistencia del aire; se compara un mismo nivel

### CIN-MVCL-T007 — Tiempo de subida y altura máxima

*Nivel:* intermedio · *Fuente:* Física esencial, pp. 171–174; Física: principios con aplicaciones, pp. 33–35

Si un cuerpo se lanza verticalmente hacia arriba con rapidez v₀, el tiempo que tarda en alcanzar la altura máxima es t_s = v₀/g, y la altura máxima medida desde el punto de lanzamiento es H_máx = v₀²/(2g). Si se conoce el tiempo de subida (o de bajada) en lugar de v₀, la altura máxima también se obtiene con H_máx = g·t²/2. Por ejemplo, con v₀ = 40 m/s: t_s = 4 s y H_máx = 80 m.

**Relaciones:** t_s = v₀/g · H_máx = v₀²/(2g) · H_máx = g·t_s²/2

### CIN-MVCL-T008 — Números de Galileo en la caída libre

*Nivel:* intermedio · *Fuente:* Física esencial, pp. 171–172

Un cuerpo que se suelta recorre, en segundos consecutivos, distancias en la proporción 1 : 3 : 5 : 7…; con g = 10 m/s², recorre 5 m en el primer segundo, 15 m en el segundo, 25 m en el tercero y 35 m en el cuarto. Por simetría, un cuerpo lanzado hacia arriba recorre 5 m en el último segundo de su subida, 15 m en el penúltimo, y así sucesivamente. Al soltarlo, en 1 s cae 5 m; en 2 s, 20 m; en 3 s, 45 m; en 4 s, 80 m.

**Relaciones:** distancias por segundo (soltado, g = 10): 5, 15, 25, 35 m… · altura caída en t segundos desde el reposo: h = 5·t²

**Condiciones:** Parte del reposo (o se cuenta desde la altura máxima)

### CIN-MVCL-T009 — Ecuaciones escalares del MVCL

*Nivel:* básico · *Fuente:* Física esencial, pp. 174

Las ecuaciones del MVCL son las del MRUV con a = g y d = h: v_f = v₀ ± g·t; v_f² = v₀² ± 2·g·h; h = v₀·t ± ½·g·t²; h = ((v₀ + v_f)/2)·t. Se usa el signo + cuando el cuerpo desciende (su rapidez aumenta) y el signo − cuando asciende (su rapidez disminuye). La cuarta ecuación no lleva signo. Estas ecuaciones escalares se aplican a un tramo en que el cuerpo solo sube o solo baja.

**Relaciones:** v_f = v₀ ± g·t · v_f² = v₀² ± 2·g·h · h = v₀·t ± ½·g·t² · h = ((v₀ + v_f)/2)·t

**Condiciones:** + si baja, − si sube; un tramo sin cambio de sentido

### CIN-MVCL-T010 — Ecuaciones vectoriales del MVCL

*Nivel:* avanzado · *Fuente:* Física esencial, pp. 176–177; Física: principios con aplicaciones, pp. 33–35

Cuando un cuerpo sube y luego baja, en lugar de dividir el movimiento en tramos se pueden usar ecuaciones vectoriales en una sola etapa: v⃗_f = v⃗₀ + g⃗·t; h⃗ = v⃗₀·t + ½·g⃗·t²; v_f² = v₀² + 2·g⃗·h⃗; h⃗ = ((v⃗₀ + v⃗_f)/2)·t. Se toma hacia arriba como positivo: la velocidad y el desplazamiento que apuntan hacia arriba llevan signo +, y los que apuntan hacia abajo, signo −; la gravedad es siempre g = −10 m/s². Un desplazamiento negativo significa que el cuerpo termina por debajo del punto de lanzamiento.

**Relaciones:** v⃗_f = v⃗₀ + g⃗·t · h⃗ = v⃗₀·t + ½·g⃗·t² · con arriba positivo: g = −10 m/s²

**Error frecuente:** Usar g = +10 m/s² con el eje positivo hacia arriba · Escribir h positivo cuando el cuerpo termina debajo del punto de lanzamiento

### CIN-MVCL-T011 — Dos instantes para una misma altura

*Nivel:* avanzado · *Fuente:* Física: principios con aplicaciones, pp. 34–35; Física esencial, pp. 178–179

Un cuerpo lanzado hacia arriba pasa dos veces por cada altura comprendida entre el punto de lanzamiento y la altura máxima: una al subir y otra al bajar. Por eso, al resolver la ecuación h = v₀·t − ½·g·t² se obtienen dos tiempos positivos, y ambos son válidos. Los dos instantes son simétricos respecto del instante de la altura máxima.

**Error frecuente:** Descartar el segundo tiempo positivo sin interpretarlo

### CIN-MVCL-T012 — Dos cuerpos en caída libre al mismo tiempo

*Nivel:* avanzado · *Fuente:* Física esencial, pp. 177, 182–196

Si dos cuerpos están en caída libre al mismo tiempo, ambos tienen la misma aceleración g, de modo que la aceleración de uno respecto del otro es cero: visto desde uno de ellos, el otro se mueve con velocidad constante. Por eso, para saber cuándo se encuentran dos cuerpos en la misma vertical, se puede usar la rapidez relativa como en el MRU. Por ejemplo, si uno se suelta desde una altura H y al mismo tiempo otro se lanza desde el suelo hacia arriba con rapidez v, se encuentran en t = H/v.

**Relaciones:** aceleración relativa = 0 · t = separación vertical / rapidez relativa

**Condiciones:** Ambos en caída libre durante todo el intervalo, en la misma vertical

### CIN-MVCL-T013 — Cuerpo soltado desde un móvil en movimiento

*Nivel:* intermedio · *Fuente:* Síntesis propia del equipo de investigación, pp. —

Cuando un cuerpo se suelta desde algo que ya se está moviendo (un globo que sube, un ascensor, un helicóptero), en el instante de soltarlo el cuerpo tiene la misma velocidad que el móvil, no velocidad cero. Por ejemplo, una piedra soltada desde un globo que sube a 10 m/s primero sigue subiendo, se detiene y luego baja. Desde ese instante la piedra está en caída libre y se trata como un lanzamiento vertical hacia arriba con v₀ igual a la velocidad del globo. Si el globo baja, la piedra empieza bajando con esa rapidez.

**Relaciones:** v₀(cuerpo) = v(móvil) en el instante de soltarlo · h⃗ = v⃗₀·t + ½·g⃗·t²

**Condiciones:** Se desprecia la resistencia del aire

**Error frecuente:** Tomar v₀ = 0 para un cuerpo soltado desde un globo o ascensor en movimiento

### CIN-MVCL-T014 — Caída libre con otra gravedad

*Nivel:* intermedio · *Fuente:* Síntesis propia del equipo de investigación, pp. —

En otro astro la aceleración de la gravedad tiene otro valor; en la Luna es aproximadamente la sexta parte de la terrestre. Las ecuaciones del MVCL son las mismas cambiando g. Para un mismo lanzamiento vertical hacia arriba con rapidez v₀, la altura máxima H = v₀²/(2g) es inversamente proporcional a g: en la Luna sería unas seis veces mayor. Para un cuerpo soltado desde una altura h, el tiempo de caída t = √(2h/g) crece si g disminuye. Si se conoce la altura y el tiempo de caída en un planeta, se puede despejar su gravedad: g = 2h/t².

**Relaciones:** H = v₀²/(2g) · t = √(2h/g) · g = 2h/t²

**Condiciones:** Caída libre en las cercanías de la superficie del astro

**Error frecuente:** Usar g = 10 m/s² cuando el problema ocurre en otro astro

## Procedimientos

### CIN-MVCL-P001 — Cómo resolver un problema de MVCL

*Nivel:* básico · *Fuente:* Física esencial, pp. 174–179

1. Identifica el tipo de lanzamiento: soltado (v₀ = 0), lanzado hacia abajo o lanzado hacia arriba. 2. Usa g = 10 m/s² salvo otra indicación. 3. Si el cuerpo solo sube o solo baja, usa las ecuaciones escalares con + al bajar y − al subir. 4. Elige la ecuación según la variable que no interviene, igual que en el MRUV. 5. Comprueba con la simetría o con los números de Galileo cuando sea posible.

**Error frecuente:** Aplicar una ecuación escalar a un tramo que incluye subida y bajada

### CIN-MVCL-P002 — Cuerpos que suben y luego bajan

*Nivel:* intermedio · *Fuente:* Física esencial, pp. 176–179

Hay dos caminos. Por tramos: 1. Calcula la subida hasta la altura máxima (t_s = v₀/g, H_máx = v₀²/2g). 2. Desde allí, trata la bajada como un cuerpo soltado. 3. Suma tiempos y alturas según lo que pidan. Con ecuaciones vectoriales: 1. Toma arriba como positivo y g = −10 m/s². 2. Si el cuerpo termina debajo del punto de lanzamiento, el desplazamiento h es negativo. 3. Resuelve en una sola ecuación y descarta los tiempos negativos. Si piden el recorrido, súmalo por tramos (subida más bajada), porque el desplazamiento no es el recorrido.

**Relaciones:** h⃗ = v⃗₀·t + ½·g⃗·t²

**Error frecuente:** Confundir el desplazamiento con el recorrido cuando el cuerpo sube y baja

### CIN-MVCL-P003 — Problemas con los números de Galileo en caída libre

*Nivel:* intermedio · *Fuente:* Física esencial, pp. 171–176

1. Verifica que el cuerpo parte del reposo (soltado) o que se cuenta desde la altura máxima. 2. Con g = 10 m/s², escribe las distancias por segundo: 5, 15, 25, 35, 45 m… 3. Si te dan la distancia en el enésimo segundo, ubica qué segundo es en la secuencia. 4. Suma las distancias de los segundos para obtener la altura total; equivale a h = 5·t². 5. Para una subida, recorre la secuencia desde la altura máxima hacia abajo.

**Relaciones:** d_n = 5·(2n − 1) m con g = 10 m/s² · h = 5·t²

### CIN-MVCL-P004 — Encuentro de dos cuerpos en la misma vertical

*Nivel:* avanzado · *Fuente:* Física esencial, pp. 177, 182–196

1. Verifica que ambos cuerpos están en caída libre desde el mismo instante. 2. Como tienen la misma aceleración g, su movimiento relativo es uniforme. 3. Si se mueven uno hacia el otro, la rapidez relativa es la suma de sus rapideces iniciales; si van en el mismo sentido, la diferencia. 4. Calcula t = separación inicial / rapidez relativa. 5. Para ubicar el punto de encuentro, calcula la posición de uno de ellos con las ecuaciones del MVCL. Si uno parte antes, primero calcula dónde está y con qué velocidad cuando parte el segundo.

**Relaciones:** t = H/(v_A + v_B) si se acercan

**Error frecuente:** Usar las ecuaciones de cada cuerpo sin aprovechar que la gravedad se cancela en el movimiento relativo

## Ejemplos resueltos

### CIN-MVCL-E001 — Objeto soltado desde una altura

*Nivel:* básico · *Fuente:* Física esencial, pp. 174–176; Física: principios con aplicaciones, pp. 31–33

**Problema:** Se deja caer una pelota desde el reposo desde una altura de 80 m. Desprecie el aire y use g = 10 m/s². Calcule el tiempo que tarda en llegar al suelo y su rapidez de impacto.

1. Como se suelta, v₀ = 0 y el cuerpo baja: se usa el signo +.
2. h = v₀·t + ½·g·t² → 80 = 5t² → t² = 16 → t = 4 s.
3. v_f = v₀ + g·t = 0 + 10 × 4 = 40 m/s.

**Respuesta:** Llega al suelo en 4 s con una rapidez de 40 m/s.

**Comprobación:** Con los números de Galileo: 5 + 15 + 25 + 35 = 80 m en 4 s.

### CIN-MVCL-E002 — Objeto lanzado hacia abajo

*Nivel:* intermedio · *Fuente:* Física: principios con aplicaciones, pp. 32–33; Física esencial, pp. 174

**Problema:** Desde lo alto de un edificio de 75 m se lanza una piedra verticalmente hacia abajo con 10 m/s. Desprecie el aire y use g = 10 m/s². ¿Cuánto tarda en llegar al suelo y con qué rapidez llega?

1. Se lanza hacia abajo: v₀ = 10 m/s, no cero. El cuerpo baja: signo +.
2. h = v₀·t + ½·g·t² → 75 = 10t + 5t² → t² + 2t − 15 = 0 → (t + 5)(t − 3) = 0.
3. Se descarta t = −5 s; t = 3 s.
4. v_f = 10 + 10 × 3 = 40 m/s.

**Respuesta:** Tarda 3 s y llega con 40 m/s.

**Comprobación:** Rapidez media = (10 + 40)/2 = 25 m/s; 25 × 3 = 75 m.

**Error frecuente:** Asignar v₀ = 0 a un lanzamiento hacia abajo

### CIN-MVCL-E003 — Lanzamiento vertical y dos instantes

*Nivel:* intermedio · *Fuente:* Física: principios con aplicaciones, pp. 33–35; Física esencial, pp. 171–174

**Problema:** Una pelota se lanza verticalmente hacia arriba desde el suelo con 20 m/s. Use g = 10 m/s². Calcule la altura máxima y los instantes en que la pelota está a 15 m de altura.

1. Altura máxima: H_máx = v₀²/(2g) = 400/20 = 20 m, alcanzada en t_s = 20/10 = 2 s.
2. Para h = 15 m (subiendo): 15 = 20t − 5t² → t² − 4t + 3 = 0 → (t − 1)(t − 3) = 0.
3. Ambas raíces son positivas: t = 1 s (subiendo) y t = 3 s (bajando).

**Respuesta:** H_máx = 20 m; está a 15 m a los 1 s y a los 3 s.

**Comprobación:** Los instantes son simétricos respecto de t = 2 s, el instante de la altura máxima.

### CIN-MVCL-E004 — Último segundo de una caída

*Nivel:* intermedio · *Fuente:* Física esencial, pp. 171–172

**Problema:** Un cuerpo se suelta desde cierta altura y en el último segundo de su caída recorre 35 m. Use g = 10 m/s². ¿Desde qué altura se soltó y cuánto duró la caída?

1. Al soltarlo, las distancias por segundo son 5, 15, 25, 35 m…
2. 35 m corresponde al cuarto segundo: la caída duró 4 s.
3. Altura total: 5 + 15 + 25 + 35 = 80 m (o h = 5 × 4² = 80 m).

**Respuesta:** Se soltó desde 80 m y la caída duró 4 s.

**Comprobación:** En 3 s cae 5 × 9 = 45 m; 80 − 45 = 35 m en el último segundo.

### CIN-MVCL-E005 — Lanzamiento hacia arriba desde un edificio

*Nivel:* avanzado · *Fuente:* Física esencial, pp. 176–179

**Problema:** Desde la azotea de un edificio de 60 m de altura se lanza una piedra verticalmente hacia arriba con 20 m/s. Use g = 10 m/s². ¿Cuánto tarda en llegar al suelo y con qué rapidez llega?

1. Se usan las ecuaciones vectoriales con arriba positivo: v₀ = +20 m/s, g = −10 m/s² y, como termina 60 m debajo del punto de lanzamiento, h = −60 m.
2. h = v₀·t + ½·g·t² → −60 = 20t − 5t² → t² − 4t − 12 = 0 → (t − 6)(t + 2) = 0.
3. Se descarta t = −2 s; t = 6 s.
4. v_f = v₀ + g·t = 20 − 10 × 6 = −40 m/s: llega con 40 m/s hacia abajo.

**Respuesta:** Tarda 6 s y llega al suelo con 40 m/s.

**Comprobación:** Por tramos: sube 2 s hasta 20 m sobre la azotea (80 m sobre el suelo); luego cae 80 m desde el reposo en 4 s; total 6 s, con v = 10 × 4 = 40 m/s.

### CIN-MVCL-E006 — Encuentro de dos pelotas en la misma vertical

*Nivel:* avanzado · *Fuente:* Física esencial, pp. 177, 182–196

**Problema:** Desde el suelo se lanza una pelota A verticalmente hacia arriba con 30 m/s; en el mismo instante, desde una altura de 90 m y en la misma vertical, se suelta una pelota B. Use g = 10 m/s². ¿Después de cuánto tiempo se encuentran y a qué altura?

1. Ambas están en caída libre desde el mismo instante, así que su movimiento relativo es uniforme.
2. Se acercan con rapidez relativa 30 + 0 = 30 m/s; la separación es 90 m: t = 90/30 = 3 s.
3. Altura de A: h = 30 × 3 − 5 × 9 = 90 − 45 = 45 m.

**Respuesta:** Se encuentran a los 3 s, a 45 m del suelo.

**Comprobación:** B cae 5 × 3² = 45 m, de modo que está a 90 − 45 = 45 m: coincide con A.

### CIN-MVCL-E007 — Velocidad, recorrido y distancia al subir y bajar

*Nivel:* avanzado · *Fuente:* Física esencial, pp. 176–179

**Problema:** Una esfera se lanza verticalmente hacia arriba con 30 m/s. Use g = 10 m/s². Determine su velocidad, su recorrido y su distancia al punto de lanzamiento 5 s después del lanzamiento.

1. Velocidad (arriba positivo): v_f = 30 − 10 × 5 = −20 m/s, es decir, 20 m/s hacia abajo.
2. Subida: t_s = 30/10 = 3 s y H_máx = 900/20 = 45 m. Durante los 2 s siguientes baja desde el reposo 5 × 2² = 20 m.
3. Recorrido: 45 + 20 = 65 m. Desplazamiento: 45 − 20 = +25 m, así que la distancia es 25 m.

**Respuesta:** Va a 20 m/s hacia abajo; recorrido = 65 m; distancia = 25 m por encima del punto de lanzamiento.

**Comprobación:** Con la ecuación vectorial: h = 30 × 5 − 5 × 25 = 150 − 125 = +25 m, que confirma la distancia.

# MPCL

## Teoría

### CIN-MPCL-T001 — Movimiento parabólico de caída libre (MPCL)

*Nivel:* básico · *Fuente:* Física esencial, pp. 205–208; Física: principios con aplicaciones, pp. 54–56

El movimiento parabólico de caída libre (MPCL) es el que realiza un cuerpo lanzado en una dirección no vertical cuando solo actúa sobre él la gravedad. Su trayectoria es una parábola. Si no hubiera gravedad, el cuerpo seguiría en línea recta en la dirección del lanzamiento. Se desprecia la resistencia del aire y, cerca de la superficie terrestre, la aceleración es g = 10 m/s², constante y vertical hacia abajo, en todo el recorrido. Ejemplos: un balón pateado, el chorro de agua de una pileta o una piedra lanzada horizontalmente desde un acantilado.

**Condiciones:** Sin resistencia del aire; g constante

### CIN-MPCL-T002 — El MPCL como unión de dos movimientos

*Nivel:* intermedio · *Fuente:* Física esencial, pp. 209–213; Física: principios con aplicaciones, pp. 54–56

Según Galileo, el MPCL resulta de dos movimientos simultáneos e independientes: en la dirección horizontal, un MRU, porque no hay aceleración horizontal; en la dirección vertical, un MVCL, porque la única aceleración es g. Ambos movimientos duran exactamente el mismo tiempo, que es el tiempo del MPCL. Por eso, si desde la misma altura se suelta una esfera y otra se lanza horizontalmente al mismo tiempo, ambas llegan al suelo a la vez.

**Relaciones:** horizontal: MRU (a_x = 0) · vertical: MVCL (a_y = g) · t_MPCL = t_horizontal = t_vertical

**Error frecuente:** Pensar que el cuerpo lanzado horizontalmente tarda más en caer que uno soltado desde la misma altura

### CIN-MPCL-T003 — Velocidad en el MPCL y sus componentes

*Nivel:* intermedio · *Fuente:* Física esencial, pp. 209, 214–215, 221; Física: principios con aplicaciones, pp. 54–56

La velocidad del proyectil es tangente a la trayectoria en cada instante. Se descompone en una componente horizontal v_x, que se mantiene constante durante todo el movimiento, y una componente vertical v_y, que cambia 10 m/s cada segundo, como en el MVCL. La rapidez en cualquier instante se obtiene con el teorema de Pitágoras. Si la velocidad forma 45° con la horizontal, sus dos componentes son iguales.

**Relaciones:** v = √(v_x² + v_y²) · v_x = constante

**Error frecuente:** Cambiar la componente horizontal durante el vuelo

### CIN-MPCL-T004 — Descomposición de la velocidad de lanzamiento

*Nivel:* básico · *Fuente:* Física esencial, pp. 216, 222; Física: principios con aplicaciones, pp. 55–59

Si un cuerpo se lanza con rapidez v formando un ángulo θ con la horizontal, sus componentes iniciales son v_x = v·cos θ y v_y = v·sen θ. Con los triángulos notables los cálculos son exactos: una velocidad de 50 m/s a 37° tiene componentes v_x = 40 m/s y v_y = 30 m/s; a 53° son v_x = 30 m/s y v_y = 40 m/s. Si el lanzamiento apunta hacia abajo, la componente vertical inicial va hacia abajo.

**Relaciones:** v_x = v·cos θ · v_y = v·sen θ · 37°: componentes 4k y 3k de una velocidad 5k

### CIN-MPCL-T005 — Lanzamiento horizontal

*Nivel:* intermedio · *Fuente:* Física esencial, pp. 210–215; Física: principios con aplicaciones, pp. 54–57

En un lanzamiento horizontal, la velocidad inicial es solo horizontal: v_y inicial = 0. En la vertical el cuerpo se comporta como si se soltara, de modo que cae 5 m en el primer segundo, 15 m en el segundo, 25 m en el tercero (con g = 10 m/s²). Si cae desde una altura h, el tiempo de caída depende solo de h: t = √(2h/g). El alcance horizontal es D = v·t. Al impactar, la velocidad combina la componente horizontal constante con la vertical adquirida, v_y = g·t.

**Relaciones:** t = √(2h/g) · D = v·t · v_y (impacto) = g·t

**Condiciones:** Lanzamiento horizontal; sin aire

### CIN-MPCL-T006 — Lanzamiento oblicuo: subida, bajada y altura máxima

*Nivel:* intermedio · *Fuente:* Física esencial, pp. 216–217; Física: principios con aplicaciones, pp. 58–60

En un lanzamiento oblicuo desde el piso, la proyección vertical es un lanzamiento hacia arriba. El tiempo de subida es t_s = v_y/g, la altura máxima es H_máx = v_y²/(2g) y, si el cuerpo vuelve al mismo nivel, el tiempo de vuelo es el doble del tiempo de subida. El movimiento es simétrico respecto de la vertical que pasa por la altura máxima: para un mismo nivel, la rapidez al subir y al bajar es la misma.

**Relaciones:** t_s = v_y/g · t_vuelo = 2·t_s (mismo nivel) · H_máx = v_y²/(2g)

### CIN-MPCL-T007 — Rapidez mínima en la altura máxima

*Nivel:* intermedio · *Fuente:* Física esencial, pp. 217–219; Física: principios con aplicaciones, pp. 55–59

En la altura máxima de un MPCL, la componente vertical de la velocidad es cero, pero la horizontal se mantiene. Por eso la velocidad en ese punto es horizontal, igual a v_x, y es la menor rapidez de todo el movimiento: v_mín = v_x. En ese punto la aceleración sigue siendo g hacia abajo.

**Relaciones:** v_mín = v_x = v·cos θ

**Error frecuente:** Afirmar que en la altura máxima la velocidad es cero · Afirmar que en la altura máxima la aceleración es cero

### CIN-MPCL-T008 — Ecuaciones generales del MPCL al mismo nivel

*Nivel:* intermedio · *Fuente:* Física esencial, pp. 222–223; Física: principios con aplicaciones, pp. 59–61

Cuando el proyectil se lanza desde el piso con rapidez v y ángulo θ, y cae al mismo nivel, se cumple: tiempo de subida t_s = v·sen θ/g; tiempo de vuelo t_v = 2·v·sen θ/g; altura máxima H_máx = (v·sen θ)²/(2g); alcance horizontal D = 2·v²·sen θ·cos θ/g = v²·sen 2θ/g. Estas fórmulas no se usan si las alturas de lanzamiento y de llegada son distintas: en ese caso se calcula primero el tiempo con la ecuación vertical.

**Relaciones:** t_s = v·sen θ/g · t_v = 2·v·sen θ/g · H_máx = (v·sen θ)²/(2g) · D = v²·sen 2θ/g

**Condiciones:** Lanzamiento y llegada al mismo nivel

**Error frecuente:** Usar D = v²·sen 2θ/g cuando hay desnivel

### CIN-MPCL-T009 — Alcance máximo y ángulos complementarios

*Nivel:* intermedio · *Fuente:* Física esencial, pp. 218–219, 224; Física: principios con aplicaciones, pp. 60–61

Con la misma rapidez de lanzamiento y llegada al mismo nivel, el alcance horizontal es máximo cuando el ángulo de lanzamiento es 45°, y vale D_máx = v²/g. Además, dos ángulos complementarios (que suman 90°, como 37° y 53°, o 30° y 60°) producen el mismo alcance horizontal, aunque con distinta altura máxima y distinto tiempo de vuelo. Estos resultados dejan de valer si hay resistencia del aire o desnivel.

**Relaciones:** D_máx = v²/g con θ = 45° · D(θ) = D(90° − θ)

**Condiciones:** Mismo nivel; misma rapidez; sin aire

### CIN-MPCL-T010 — Relación entre altura máxima y alcance

*Nivel:* avanzado · *Fuente:* Física esencial, pp. 225

Para un cuerpo lanzado desde el piso que cae al mismo nivel, la altura máxima y el alcance horizontal se relacionan con el ángulo de lanzamiento mediante tan θ = 4·H_máx/D. Por ejemplo, si el alcance es 20 m y tan θ = 4, la altura máxima es 20 m. Esta relación no depende de la rapidez de lanzamiento ni de g.

**Relaciones:** tan θ = 4·H_máx/D

**Condiciones:** Mismo nivel

### CIN-MPCL-T011 — Distancias horizontales proporcionales al tiempo

*Nivel:* intermedio · *Fuente:* Física esencial, pp. 211, 218

Como la proyección horizontal es un MRU, en intervalos de tiempo iguales el proyectil avanza distancias horizontales iguales, y las distancias horizontales son proporcionales a los tiempos. Si entre dos puntos avanza horizontalmente d y entre otros dos avanza 3d, el segundo tramo dura el triple que el primero. Esta propiedad permite hallar tiempos sin conocer la rapidez.

**Relaciones:** D₁/D₂ = t₁/t₂

### CIN-MPCL-T012 — Ecuaciones vectoriales del MPCL

*Nivel:* avanzado · *Fuente:* Física esencial, pp. 220–221; Física: principios con aplicaciones, pp. 56–61

Cuando el proyectil sube y luego baja hasta un nivel distinto del de lanzamiento, en la vertical se usan las ecuaciones vectoriales del MVCL con arriba positivo y g = −10 m/s²: v⃗_y,f = v⃗_y,0 + g⃗·t; h⃗ = v⃗_y,0·t + ½·g⃗·t²; h⃗ = ((v⃗_y,0 + v⃗_y,f)/2)·t. Un desplazamiento vertical negativo indica que el cuerpo termina debajo del punto de lanzamiento. En la horizontal se sigue usando D = v_x·t con el mismo tiempo.

**Relaciones:** v⃗_y,f = v⃗_y,0 + g⃗·t · h⃗ = v⃗_y,0·t + ½·g⃗·t² · D = v_x·t

**Error frecuente:** Escribir h positivo cuando el proyectil cae por debajo del punto de lanzamiento

### CIN-MPCL-T013 — El MPCL como MRU en la dirección de lanzamiento más caída libre

*Nivel:* avanzado · *Fuente:* Física esencial, pp. 226–227

Otra forma de ver el MPCL es como la suma de un MRU en la dirección de la velocidad de lanzamiento y una caída libre vertical: si no hubiera gravedad, el cuerpo avanzaría v·t en línea recta; la gravedad lo hace caer ½·g·t² por debajo de esa recta. Por eso un proyectil apuntado directamente a un blanco lejano impacta por debajo de él, a una distancia vertical de ½·g·t², donde t es el tiempo de vuelo.

**Relaciones:** d⃗ = v⃗·t + ½·g⃗·t² · caída bajo la línea de tiro = ½·g·t²

### CIN-MPCL-T014 — Ecuación de la trayectoria

*Nivel:* avanzado · *Fuente:* Física esencial, pp. 229; Física: principios con aplicaciones, pp. 62

Si se coloca el origen en el punto de lanzamiento, eliminando el tiempo entre las ecuaciones horizontal y vertical se obtiene y = x·tan θ − g·x²/(2·v²·cos² θ). Es una ecuación de la forma y = b·x − c·x², la de una parábola; por eso la trayectoria del proyectil es parabólica. No se aplica a un lanzamiento vertical, en el que la componente horizontal es cero.

**Relaciones:** y = x·tan θ − g·x²/(2·v²·cos² θ)

**Condiciones:** v_x ≠ 0; sin aire

### CIN-MPCL-T015 — MPCL sobre un plano inclinado liso

*Nivel:* avanzado · *Fuente:* Física esencial, pp. 228

Si una esfera se lanza sobre la superficie de un plano inclinado liso que forma un ángulo α con la horizontal, se mueve sobre el plano como en un MPCL, pero con una aceleración menor: la componente de la gravedad paralela al plano, g* = g·sen α. El problema se resuelve igual que un MPCL, reemplazando g por g*. Por ejemplo, en un plano de 30°, g* = 10 × 1/2 = 5 m/s².

**Relaciones:** g* = g·sen α

**Condiciones:** Plano liso (sin rozamiento)

## Procedimientos

### CIN-MPCL-P001 — Cómo resolver un problema de MPCL

*Nivel:* básico · *Fuente:* Física esencial, pp. 209–223

1. Descompón la velocidad de lanzamiento en v_x y v_y (usa triángulos notables si el ángulo es 37°, 53°, 30°, 60° o 45°). 2. En la horizontal aplica MRU: D = v_x·t. 3. En la vertical aplica MVCL con v_y como rapidez inicial. 4. Usa el tiempo como enlace: es el mismo en ambas proyecciones. 5. Obtén el tiempo de la proyección donde tengas más datos y reemplázalo en la otra. 6. Si piden la velocidad en un punto, combina v_x y v_y con Pitágoras.

**Relaciones:** D = v_x·t · ecuaciones del MVCL en la vertical

**Error frecuente:** Usar la rapidez total v en lugar de sus componentes

### CIN-MPCL-P002 — Lanzamiento horizontal desde una altura

*Nivel:* intermedio · *Fuente:* Física esencial, pp. 210–215; Física: principios con aplicaciones, pp. 54–57

1. Anota que la velocidad vertical inicial es cero. 2. Con la altura h, calcula el tiempo de caída: h = ½·g·t² (o con los números de Galileo: 5, 15, 25 m…). 3. Calcula el alcance horizontal: D = v·t. 4. Si piden la velocidad de impacto, calcula v_y = g·t y combínala con la horizontal: v = √(v² + v_y²). 5. Si te dan el alcance en lugar de la altura, obtén primero el tiempo con D = v·t.

**Relaciones:** h = ½·g·t² · D = v·t · v_impacto = √(v_x² + v_y²)

### CIN-MPCL-P003 — Lanzamiento oblicuo que cae al mismo nivel

*Nivel:* intermedio · *Fuente:* Física esencial, pp. 216–225

1. Descompón la velocidad: v_x = v·cos θ y v_y = v·sen θ. 2. Tiempo de subida: t_s = v_y/g; tiempo de vuelo: el doble. 3. Altura máxima: H_máx = v_y²/(2g). 4. Alcance: D = v_x·t_vuelo. 5. Si te dan el ángulo y una de las magnitudes (alcance o altura), usa tan θ = 4·H_máx/D. 6. Si comparan dos ángulos complementarios con la misma rapidez, el alcance es el mismo.

**Relaciones:** t_v = 2·v_y/g · H_máx = v_y²/(2g) · D = v_x·t_v

### CIN-MPCL-P004 — Lanzamientos con desnivel

*Nivel:* avanzado · *Fuente:* Física esencial, pp. 220–221; Física: principios con aplicaciones, pp. 56–61

1. Toma arriba como positivo y ubica el punto de llegada respecto del de lanzamiento: si está debajo, el desplazamiento vertical es negativo. 2. Escribe la ecuación vertical vectorial: h = v_y·t − 5·t². 3. Resuelve la ecuación de segundo grado y quédate con la raíz positiva que corresponde a la llegada. 4. Con ese tiempo, calcula D = v_x·t. 5. No uses las fórmulas generales del mismo nivel.

**Relaciones:** h⃗ = v⃗_y·t + ½·g⃗·t² · D = v_x·t

**Error frecuente:** Usar t_vuelo = 2·v_y/g cuando el nivel de llegada es distinto

### CIN-MPCL-P005 — Velocidad del proyectil en un punto

*Nivel:* intermedio · *Fuente:* Física esencial, pp. 214–215, 220–221

1. La componente horizontal es siempre v_x. 2. Calcula la componente vertical en ese instante con v_y,f = v_y,0 ± g·t (o con la ecuación vectorial). 3. La rapidez es √(v_x² + v_y²). 4. Si te dicen que la velocidad forma un ángulo conocido con la horizontal, usa el triángulo de velocidades: por ejemplo, a 45° las componentes son iguales, y con 37° o 53° se cumple la relación 3 : 4 : 5. 5. En la altura máxima, la rapidez es mínima e igual a v_x.

**Relaciones:** v = √(v_x² + v_y²)

### CIN-MPCL-P006 — Proyectil que impacta en un plano inclinado o en un blanco

*Nivel:* avanzado · *Fuente:* Física esencial, pp. 226–227

1. Coloca el origen en el punto de lanzamiento. 2. Escribe la posición en el instante del impacto: horizontal x = v_x·t, vertical y = v_y·t − 5·t² (o, si se lanza horizontalmente, una caída de 5·t²). 3. Usa la geometría del plano: la relación entre y y x está dada por la inclinación (por ejemplo, con 37°, y/x = 3/4). 4. Resuelve para t y calcula la distancia pedida. 5. Alternativa: considera el MPCL como un MRU en la dirección de lanzamiento más una caída de ½·g·t² y usa el triángulo que se forma.

**Relaciones:** x = v_x·t · y = v_y·t − ½·g·t²

## Ejemplos resueltos

### CIN-MPCL-E001 — Lanzamiento horizontal desde una mesa

*Nivel:* básico · *Fuente:* Física esencial, pp. 210–215; Física: principios con aplicaciones, pp. 54–57

**Problema:** Una pelota sale horizontalmente de una mesa de 20 m de altura con rapidez de 8 m/s. Use g = 10 m/s². Calcule el tiempo de caída y la distancia horizontal recorrida.

1. Vertical: la velocidad vertical inicial es cero; 20 = ½ × 10 × t² → t² = 4 → t = 2 s.
2. Horizontal (MRU): D = 8 × 2 = 16 m.

**Respuesta:** Tiempo de caída: 2 s. Alcance horizontal: 16 m.

**Comprobación:** Con los números de Galileo, en 2 s cae 5 + 15 = 20 m, que es la altura de la mesa.

### CIN-MPCL-E002 — Alcance y rapidez de impacto

*Nivel:* intermedio · *Fuente:* Física: principios con aplicaciones, pp. 56–61; Física esencial, pp. 214–215

**Problema:** Una pelota se lanza horizontalmente a 8 m/s desde 45 m de altura. Use g = 10 m/s². Determine el alcance horizontal y la rapidez con que impacta en el suelo.

1. Tiempo de caída: 45 = 5t² → t = 3 s.
2. Alcance: D = 8 × 3 = 24 m.
3. Al impactar: v_x = 8 m/s y v_y = 10 × 3 = 30 m/s.
4. Rapidez: v = √(8² + 30²) = √964 ≈ 31,05 m/s.

**Respuesta:** Alcance: 24 m; rapidez de impacto ≈ 31,05 m/s.

**Comprobación:** La rapidez de impacto es mayor que cada componente, como debe ser.

### CIN-MPCL-E003 — Lanzamiento oblicuo desde el piso

*Nivel:* intermedio · *Fuente:* Física esencial, pp. 216–223

**Problema:** Un proyectil se lanza desde el piso con 25 m/s formando 53° con la horizontal y cae al mismo nivel. Use g = 10 m/s². Calcule el tiempo de vuelo, la altura máxima y el alcance horizontal.

1. Componentes (triángulo de 37° y 53°): v_x = 25 × 3/5 = 15 m/s; v_y = 25 × 4/5 = 20 m/s.
2. Tiempo de subida: 20/10 = 2 s; tiempo de vuelo: 4 s.
3. Altura máxima: 20²/(2 × 10) = 20 m.
4. Alcance: D = 15 × 4 = 60 m.

**Respuesta:** t_vuelo = 4 s; H_máx = 20 m; D = 60 m.

**Comprobación:** Con la fórmula general: D = v²·sen 2θ/g = 625 × 2 × (4/5)(3/5)/10 = 60 m. Lanzado a 37° (complementario) con la misma rapidez, también alcanzaría 60 m.

### CIN-MPCL-E004 — Alcance máximo

*Nivel:* intermedio · *Fuente:* Física esencial, pp. 224–225; Física: principios con aplicaciones, pp. 60–61

**Problema:** Con una rapidez de lanzamiento de 30 m/s, ¿cuál es el máximo alcance horizontal que puede lograr un proyectil lanzado desde el piso, y qué altura máxima alcanza en ese caso? Use g = 10 m/s².

1. El alcance es máximo con θ = 45°: D_máx = v²/g = 900/10 = 90 m.
2. A 45°, v_y = 30 × √2/2 = 15√2 m/s.
3. H_máx = v_y²/(2g) = 450/20 = 22,5 m.

**Respuesta:** D_máx = 90 m; H_máx = 22,5 m.

**Comprobación:** Se cumple tan 45° = 4 × 22,5/90 = 1.

### CIN-MPCL-E005 — Lanzamiento oblicuo desde una azotea

*Nivel:* avanzado · *Fuente:* Física esencial, pp. 220–221; Física: principios con aplicaciones, pp. 56–61

**Problema:** Desde la azotea de un edificio de 20 m de altura se lanza una piedra con 25 m/s formando 37° sobre la horizontal. Use g = 10 m/s². ¿Cuánto tarda en llegar al suelo y a qué distancia horizontal del edificio cae?

1. Componentes: v_x = 25 × 4/5 = 20 m/s; v_y = 25 × 3/5 = 15 m/s hacia arriba.
2. Vertical (arriba positivo; el suelo está 20 m debajo): −20 = 15t − 5t² → t² − 3t − 4 = 0 → (t − 4)(t + 1) = 0.
3. Se descarta t = −1 s; t = 4 s.
4. Horizontal: D = 20 × 4 = 80 m.

**Respuesta:** Llega al suelo a los 4 s, a 80 m del edificio.

**Comprobación:** Por tramos: sube 1,5 s hasta 11,25 m sobre la azotea; desde 31,25 m cae en √(2 × 31,25/10) = 2,5 s; total 4 s.

**Error frecuente:** Usar t_vuelo = 2·v_y/g = 3 s, que solo vale si cae al mismo nivel

### CIN-MPCL-E006 — Altura máxima a partir del alcance

*Nivel:* avanzado · *Fuente:* Física esencial, pp. 225

**Problema:** Un proyectil lanzado desde el piso con un ángulo de 37° cae al mismo nivel a 80 m del punto de lanzamiento. ¿Qué altura máxima alcanzó?

1. Al mismo nivel se cumple tan θ = 4·H_máx/D.
2. tan 37° = 3/4, así que 3/4 = 4·H_máx/80.
3. H_máx = 80 × 3/16 = 15 m.

**Respuesta:** La altura máxima es 15 m.

**Comprobación:** La relación no depende de la rapidez; se puede comprobar que con la rapidez que produce 80 m de alcance, la altura máxima resulta 15 m.

### CIN-MPCL-E007 — Rapidez mínima de un proyectil

*Nivel:* intermedio · *Fuente:* Física esencial, pp. 217–218

**Problema:** Un proyectil se lanza desde el piso formando 53° con la horizontal y su rapidez mínima durante el vuelo es 12 m/s. Use g = 10 m/s². Determine la rapidez de lanzamiento y la altura máxima.

1. La rapidez mínima ocurre en la altura máxima y es igual a la componente horizontal: v_x = 12 m/s.
2. Con 53°: v_x = v × 3/5 = 12 → v = 20 m/s; entonces v_y = 20 × 4/5 = 16 m/s.
3. H_máx = 16²/(2 × 10) = 256/20 = 12,8 m.

**Respuesta:** Rapidez de lanzamiento: 20 m/s; altura máxima: 12,8 m.

**Comprobación:** Se verifica √(12² + 16²) = 20 m/s.

# MCU

## Teoría

### CIN-MCU-T001 — Movimiento circunferencial y sus elementos

*Nivel:* básico · *Fuente:* Física esencial, pp. 259–261; Física: principios con aplicaciones, pp. 106

El movimiento circunferencial es el que realiza un móvil cuya trayectoria es una circunferencia; por ejemplo, un punto de una rueda, de las hélices de un ventilador o de un carrusel. Sus elementos son: el centro de la circunferencia, el radio R (en m), el tiempo transcurrido t (en s), el ángulo barrido θ, también llamado desplazamiento angular, medido en radianes (rad), y la longitud de arco s recorrida (en m). En este corpus se estudia solo el movimiento circunferencial uniforme (MCU).

### CIN-MCU-T002 — Radián y relación entre arco y ángulo

*Nivel:* básico · *Fuente:* Física esencial, pp. 261, 274

El radián es la unidad del ángulo barrido. La longitud de arco recorrida es igual al ángulo barrido, en radianes, multiplicado por el radio: s = θ·R. Una vuelta completa equivale a 2π rad (360°), media vuelta a π rad (180°) y un cuarto de vuelta a π/2 rad (90°). Para convertir grados a radianes se multiplica por π/180; por ejemplo, 120° = 2π/3 rad.

**Relaciones:** s = θ·R (θ en rad) · 1 vuelta = 2π rad = 360° · θ(rad) = θ(°)·π/180

**Error frecuente:** Usar el ángulo en grados en s = θ·R

### CIN-MCU-T003 — Movimiento circunferencial uniforme (MCU)

*Nivel:* básico · *Fuente:* Física esencial, pp. 261–262; Física: principios con aplicaciones, pp. 106–107

El movimiento circunferencial uniforme (MCU) es el que realiza un móvil sobre una circunferencia con rapidez angular constante. Sus características son: en tiempos iguales recorre arcos iguales y barre ángulos iguales, y los arcos y ángulos barridos son proporcionales al tiempo. Al igual que en el MRU, su rapidez es constante; la diferencia es que la dirección de la velocidad cambia continuamente.

**Condiciones:** Trayectoria circunferencial y rapidez angular constante

### CIN-MCU-T004 — Rapidez angular

*Nivel:* básico · *Fuente:* Física esencial, pp. 262–263

La rapidez angular ω indica qué ángulo barre el móvil por unidad de tiempo: ω = θ/t, y se mide en rad/s. Por ejemplo, ω = 2π rad/s significa que el móvil da una vuelta completa cada segundo. De esta relación se obtiene el ángulo barrido: θ = ω·t. La rapidez angular es el módulo de la velocidad angular, que se representa con un vector perpendicular al plano de giro (regla de la mano derecha).

**Relaciones:** ω = θ/t · θ = ω·t · unidad: rad/s

### CIN-MCU-T005 — Rapidez tangencial y su relación con la rapidez angular

*Nivel:* básico · *Fuente:* Física esencial, pp. 261, 263; Física: principios con aplicaciones, pp. 106–107

La rapidez tangencial (o lineal) v indica la longitud de arco que recorre el móvil por unidad de tiempo: v = s/t, en m/s. Como s = θ·R, se cumple v = ω·R. La velocidad tangencial es siempre tangente a la circunferencia; en el MCU su módulo es constante, pero su dirección cambia en cada instante.

**Relaciones:** v = s/t · v = ω·R

### CIN-MCU-T006 — Periodo y frecuencia

*Nivel:* básico · *Fuente:* Física esencial, pp. 265–266; Física: principios con aplicaciones, pp. 108

El periodo T es el tiempo que tarda el móvil en dar una vuelta completa; se mide en segundos. La frecuencia f es el número de vueltas por unidad de tiempo; es la inversa del periodo, f = 1/T, y se mide en hertz (Hz = 1/s). Se calcula también como f = número de vueltas / tiempo. Como en una vuelta se barren 2π rad, ω = 2π/T = 2π·f, y la rapidez tangencial es v = 2π·R/T = 2π·R·f.

**Relaciones:** T = 1/f · f = n.º de vueltas / tiempo · ω = 2π/T = 2π·f · v = 2π·R/T

### CIN-MCU-T007 — Revoluciones por minuto (RPM)

*Nivel:* básico · *Fuente:* Física esencial, pp. 266–267

La frecuencia también se expresa en revoluciones por minuto (RPM o r.p.m.), es decir, vueltas por minuto. Para convertirla a hertz se divide entre 60: 1 RPM = 1/60 Hz. Por ejemplo, 360 RPM = 6 Hz y 240 RPM = 4 Hz. Luego, ω = 2π·f; con 240 RPM, ω = 8π rad/s.

**Relaciones:** f (Hz) = f (RPM)/60

**Error frecuente:** Usar las RPM directamente como si fueran Hz

### CIN-MCU-T008 — Aceleración centrípeta

*Nivel:* intermedio · *Fuente:* Física esencial, pp. 267–268; Física: principios con aplicaciones, pp. 106–108

En el MCU la rapidez es constante, pero la velocidad cambia de dirección en cada instante; por eso el móvil sí tiene aceleración. Esa aceleración apunta en todo momento hacia el centro de la circunferencia y se llama aceleración centrípeta. Su módulo es a_c = v²/R = ω²·R, en m/s². Para una misma rapidez, es menor cuanto mayor es el radio. En función del periodo o la frecuencia: a_c = 4π²·R/T² = 4π²·R·f².

**Relaciones:** a_c = v²/R = ω²·R · a_c = 4π²·R·f²

**Condiciones:** Dirigida hacia el centro

**Error frecuente:** Concluir que la aceleración es cero porque la rapidez es constante

### CIN-MCU-T009 — Puntos de un mismo disco o poleas concéntricas

*Nivel:* intermedio · *Fuente:* Física esencial, pp. 263–264

Cuando un disco gira, todos sus puntos tienen la misma rapidez angular y el mismo periodo; lo mismo ocurre con dos poleas unidas por un mismo eje (concéntricas o solidarias): ω_A = ω_B. En cambio, la rapidez tangencial de cada punto es proporcional a su distancia al eje: v_A/R_A = v_B/R_B. Los puntos de la periferia son los más rápidos y el centro no se mueve.

**Relaciones:** ω_A = ω_B · v_A/R_A = v_B/R_B

**Condiciones:** Mismo disco o poleas en el mismo eje

**Error frecuente:** Asignar la misma rapidez tangencial a puntos a distinta distancia del eje

### CIN-MCU-T010 — Transmisión de movimiento: faja y engranajes en contacto

*Nivel:* intermedio · *Fuente:* Física esencial, pp. 264

Cuando dos poleas están unidas por una faja que no resbala, o cuando dos discos o engranajes giran en contacto sin deslizar, los puntos de sus periferias tienen la misma rapidez tangencial: v_A = v_B, es decir, ω_A·R_A = ω_B·R_B. Por eso la polea más pequeña gira más rápido: su rapidez angular es inversamente proporcional a su radio. En la faja ambas poleas giran en el mismo sentido; en los discos en contacto, en sentidos opuestos.

**Relaciones:** v_A = v_B · ω_A·R_A = ω_B·R_B · f_A·R_A = f_B·R_B

**Condiciones:** La faja o el contacto no resbalan

**Error frecuente:** Igualar las rapideces angulares de poleas unidas por una faja

### CIN-MCU-T011 — Encuentro y alcance de móviles en una circunferencia

*Nivel:* avanzado · *Fuente:* Física esencial, pp. 264–265

Si dos móviles recorren una misma circunferencia con MCU y están separados un ángulo θ, se pueden aplicar ideas análogas a las del MRU. Si van uno hacia el otro, en sentidos opuestos, se encuentran en t_e = θ/(ω_A + ω_B). Si van en el mismo sentido y el de atrás es más rápido, lo alcanza en t_a = θ/(ω_A − ω_B). El ángulo θ se expresa en radianes.

**Relaciones:** t_e = θ/(ω_A + ω_B) · t_a = θ/(ω_A − ω_B), con ω_A > ω_B

### CIN-MCU-T012 — Comparación entre el MCU y el MRU

*Nivel:* intermedio · *Fuente:* Física esencial, pp. 261–262; Física: principios con aplicaciones, pp. 106–107

El MCU tiene ecuaciones análogas a las del MRU: θ = ω·t corresponde a d = v·t, y la rapidez angular ω cumple el papel de la rapidez v. La diferencia física importante es que en el MRU la velocidad es constante y la aceleración es cero, mientras que en el MCU la rapidez es constante pero la velocidad cambia de dirección, por lo que existe aceleración centrípeta.

**Relaciones:** MRU: d = v·t · MCU: θ = ω·t

## Procedimientos

### CIN-MCU-P001 — Cómo resolver un problema de MCU

*Nivel:* básico · *Fuente:* Física esencial, pp. 262–267

1. Identifica los datos y conviértelos: ángulos a radianes, RPM a Hz (dividiendo entre 60), cm a m. 2. Si te dan vueltas y tiempo, calcula f = vueltas/tiempo y luego ω = 2π·f. 3. Usa θ = ω·t para ángulos, s = θ·R para arcos y v = ω·R para la rapidez tangencial. 4. Si piden el periodo, T = 1/f = 2π/ω. 5. Deja π en el resultado salvo que pidan un valor numérico.

**Relaciones:** θ = ω·t · v = ω·R · ω = 2π·f

**Error frecuente:** No convertir RPM a Hz o grados a radianes

### CIN-MCU-P002 — Problemas de transmisión de movimiento

*Nivel:* intermedio · *Fuente:* Física esencial, pp. 263–264

1. Identifica cómo están conectadas las poleas: por un mismo eje (solidarias) o por una faja o contacto. 2. Si comparten eje: igualan la rapidez angular (ω_A = ω_B). 3. Si están unidas por faja o en contacto: igualan la rapidez tangencial (ω_A·R_A = ω_B·R_B). 4. En sistemas de varias poleas, avanza de una en una aplicando la regla correspondiente en cada unión. 5. Para el bloque que cuelga de una cuerda enrollada en una polea, su rapidez es la rapidez tangencial del borde de esa polea.

**Relaciones:** eje común: ω_A = ω_B · faja o contacto: ω_A·R_A = ω_B·R_B

**Error frecuente:** Aplicar la regla equivocada en cada unión

### CIN-MCU-P003 — Aceleración centrípeta en un problema

*Nivel:* intermedio · *Fuente:* Física esencial, pp. 267–268; Física: principios con aplicaciones, pp. 107–108

1. Convierte la frecuencia a Hz y el radio a metros. 2. Calcula ω = 2π·f o v = ω·R, según el dato que tengas. 3. Usa a_c = ω²·R si conoces ω, o a_c = v²/R si conoces v. 4. Expresa el resultado en m/s², dejando π² si corresponde. 5. Recuerda que la aceleración apunta hacia el centro.

**Relaciones:** a_c = ω²·R = v²/R

### CIN-MCU-P004 — Encuentro y alcance en una circunferencia

*Nivel:* avanzado · *Fuente:* Física esencial, pp. 264–265

1. Expresa la separación angular inicial en radianes. 2. Determina si los móviles van en sentidos opuestos (encuentro) o en el mismo sentido (alcance). 3. Encuentro: t = θ/(ω_A + ω_B). Alcance: t = θ/(ω_A − ω_B), con ω_A > ω_B. 4. Si los datos están en rapidez tangencial sobre la misma circunferencia, puedes usar los arcos y las rapideces tangenciales como en el MRU.

**Relaciones:** t_e = θ/(ω_A + ω_B) · t_a = θ/(ω_A − ω_B)

## Ejemplos resueltos

### CIN-MCU-E001 — Ángulo barrido y arco recorrido

*Nivel:* básico · *Fuente:* Física esencial, pp. 262–263, 274

**Problema:** Un niño viaja sentado a 4 m del eje de un carrusel que gira con MCU con rapidez angular de 0,5 rad/s. Determine el ángulo barrido y el arco que recorre el niño en 20 s, y su rapidez tangencial.

1. θ = ω·t = 0,5 × 20 = 10 rad.
2. s = θ·R = 10 × 4 = 40 m.
3. v = ω·R = 0,5 × 4 = 2 m/s.

**Respuesta:** Barre 10 rad, recorre 40 m y su rapidez tangencial es 2 m/s.

**Comprobación:** v = s/t = 40/20 = 2 m/s, coincide con ω·R.

### CIN-MCU-E002 — Vueltas, frecuencia, periodo y rapidez

*Nivel:* básico · *Fuente:* Física esencial, pp. 265–266; Física: principios con aplicaciones, pp. 108

**Problema:** Una plataforma gira uniformemente y completa 18 vueltas en 6 s. Un punto está a 0,5 m del eje. Calcule la frecuencia, el periodo, la rapidez angular y la rapidez tangencial del punto.

1. f = 18/6 = 3 Hz.
2. T = 1/f = 1/3 s.
3. ω = 2π·f = 6π rad/s.
4. v = ω·R = 6π × 0,5 = 3π m/s.

**Respuesta:** f = 3 Hz; T = 1/3 s; ω = 6π rad/s; v = 3π m/s.

**Comprobación:** f·T = 3 × (1/3) = 1, como debe ser.

### CIN-MCU-E003 — Frecuencia en RPM y aceleración centrípeta

*Nivel:* intermedio · *Fuente:* Física esencial, pp. 266–268

**Problema:** La rueda de una bicicleta gira uniformemente a 240 RPM. Si su radio es 0,5 m, determine la rapidez angular, la rapidez de un punto de su periferia y su aceleración centrípeta.

1. f = 240/60 = 4 Hz.
2. ω = 2π·f = 8π rad/s.
3. v = ω·R = 8π × 0,5 = 4π m/s.
4. a_c = ω²·R = (8π)² × 0,5 = 32π² m/s².

**Respuesta:** ω = 8π rad/s; v = 4π m/s; a_c = 32π² m/s² (≈ 316 m/s²), dirigida al centro.

**Comprobación:** Con a_c = v²/R = (4π)²/0,5 = 32π² m/s² se obtiene el mismo resultado.

### CIN-MCU-E004 — Poleas unidas por una faja

*Nivel:* intermedio · *Fuente:* Física esencial, pp. 264

**Problema:** Dos poleas de radios 10 cm y 30 cm están unidas por una faja que no resbala. Si la polea pequeña gira a 90 RPM, ¿a cuántas RPM gira la grande?

1. Unidas por faja: los puntos del borde tienen la misma rapidez tangencial, así que f_A·R_A = f_B·R_B.
2. 90 × 10 = f_B × 30.
3. f_B = 900/30 = 30 RPM.

**Respuesta:** La polea grande gira a 30 RPM.

**Comprobación:** La polea grande, al tener el triple de radio, gira tres veces más lento.

**Error frecuente:** Igualar las RPM de ambas poleas

### CIN-MCU-E005 — Poleas solidarias y faja

*Nivel:* avanzado · *Fuente:* Física esencial, pp. 263–264

**Problema:** Las poleas A (radio 20 cm) y B (radio 5 cm) están fijas al mismo eje. La polea B está unida por una faja a la polea C (radio 10 cm). Si A gira con 6 rad/s, ¿cuál es la rapidez angular de C y la rapidez tangencial de un punto del borde de A?

1. A y B comparten eje: ω_B = ω_A = 6 rad/s.
2. B y C están unidas por faja: ω_B·R_B = ω_C·R_C → 6 × 5 = ω_C × 10 → ω_C = 3 rad/s.
3. Borde de A: v_A = ω_A·R_A = 6 × 0,2 = 1,2 m/s.

**Respuesta:** ω_C = 3 rad/s; v_A = 1,2 m/s.

**Comprobación:** Rapidez del borde de B: 6 × 0,05 = 0,3 m/s, igual a la del borde de C: 3 × 0,1 = 0,3 m/s.

### CIN-MCU-E006 — Encuentro de dos móviles en una circunferencia

*Nivel:* avanzado · *Fuente:* Física esencial, pp. 264–265

**Problema:** Dos móviles A y B parten de extremos opuestos de un diámetro de una pista circular y giran en sentidos opuestos, uno hacia el otro, con rapideces angulares de π rad/s y 3π rad/s. ¿Después de cuánto tiempo se encuentran por primera vez?

1. Parten de extremos de un diámetro: la separación angular es π rad.
2. Van en sentidos opuestos: t_e = θ/(ω_A + ω_B) = π/(π + 3π) = π/(4π).
3. t_e = 1/4 s = 0,25 s.

**Respuesta:** Se encuentran a los 0,25 s.

**Comprobación:** En 0,25 s, A barre π/4 rad y B barre 3π/4 rad; la suma es π rad, la separación inicial.
