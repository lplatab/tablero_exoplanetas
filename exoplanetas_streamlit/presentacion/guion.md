# Guion · ¿Planeta o impostor? (15 minutos)

Hablado: 13:00. Quedan 2:00 para preguntas. Al lado de cada título va el tiempo de la diapositiva y, entre
paréntesis, el reloj acumulado al terminarla. Avanzar con AvPág; los anexos (barra lateral, «Mostrar anexos»)
solo se abren si preguntan. Las frases entre comillas son una guía, no para leer palabra por palabra.

## 1 · Pregunta de investigación · 0:45 (0:45)
- Pulsar ▶ en la animación al empezar a hablar.
- «Kepler no ve planetas: ve estrellas que pierden un poco de brillo cada cierto tiempo. Esa caída puede ser un
  planeta… o un impostor.»
- «Un comité tiene 20 noches de telescopio y 1.977 candidatos. Mi pregunta: ¿se pueden ordenar para no gastar
  noches en impostores?»
- «El éxito se mide así: cuántos falsos positivos quedan entre los 20 primeros de la lista.»

## 2 · Motivación: el tránsito · 1:15 (2:00)
- Pestaña «Desde arriba», pulsar ▶: «Cada vez que el planeta cruza entre la estrella y nosotros, el brillo cae, y
  la caída se repite con el periodo de la órbita.»
- «La Tierra frente al Sol tapa 84 partes por millón durante unas 13 horas, una vez al año. Por eso Kepler midió
  cuatro años con muchísima precisión.»
- Pestaña «De cerca»: subir el radio a 20 R⊕ y luego el impacto b a 1,1. «Tres números describen el tránsito:
  profundidad, duración y periodo. La profundidad da el tamaño del planeta frente a la estrella.»

## 3 · Motivación: los impostores · 2:00 (4:00)
- «El problema: otras cosas producen caídas parecidas. Son cuatro, y cada una deja una huella en la tabla.»
- Binaria eclipsante, subir el impacto a 1,3: «Una estrella compañera tapa demasiado y el eclipse queda en V.
  El 99,7 % de los objetos con Rp/R* mayor que 0,3 son falsos positivos.»
- Binaria de fondo, pulsar ▶: «Una binaria lejana, diluida por la luz de la estrella, parece un planeta. La
  delata el centroide: la luz que falta sale de otro punto. Si se corre más de un segundo de arco, 93,1 % son
  falsos positivos.»
- Densidad, mover la duración: «Con el periodo y la duración se calcula la densidad de la estrella. Si no
  coincide con la del catálogo, la señal viene de otra estrella: 86,3 %.»
- Varios planetas, pulsar ▶: «Y la huella al revés: si una estrella tiene varios candidatos, casi siempre son
  planetas. 19,1 % de falsos positivos frente a 77,8 % de los solitarios.»

## 4 · Justificación y objetivo · 1:00 (5:00)
- [Una frase propia: por qué escogí este problema.]
- «En la práctica, una lista bien ordenada ahorra noches de telescopio. En estadística, el caso junta cuatro
  trampas que en los cursos se ven por separado.» Señalar las tarjetas: fuga, estrellas repetidas, señal más
  débil y una métrica que solo mira la cabeza de la lista.
- Leer el objetivo.

## 5 · Flujo de trabajo · 0:45 (5:45)
- «Siete pasos: quité las columnas que traen la respuesta, partí por estrella, comparé tres modelos, los
  expliqué, calibré las probabilidades y armé la lista. La prueba la miré una sola vez, con el modelo ya elegido.»
- Señalar el diagrama en «Candidato»: «El modelo trabaja aquí: después de la revisión automática y antes de la
  validación.»

## 6 · Los datos · 1:15 (7:00)
- «La tabla KOI de la NASA: 9.564 objetos y 153 columnas. 7.587 tienen respuesta; los 1.977 candidatos se
  apartan para la decisión.»
- «Me quedé con 27 variables físicas. Quedaron fuera koi_score, las banderas y hasta la procedencia del catálogo,
  porque delatan la clase.»
- Cambiar el control a «Por fila»: «938 estrellas tienen más de un objeto. Si parto por fila, la misma estrella
  cae en entrenamiento y en prueba.» Volver a «Por estrella»: «Por eso partí 60/20/20 por estrella.»

## 7 · Resultados · 1:15 (8:15)
- «Los tres modelos pasan con holgura la meta de AUC 0,85. Elegí gradient boosting: 0,995 en validación.»
- «En prueba, con estrellas que nunca vio: AUC 0,994 y cero falsos positivos entre los 20 primeros. Ordenando
  por tamaño se habrían perdido 18 noches; al azar, cerca de 13.»
- «Y la probabilidad está calibrada: Brier 0,025.»

## 8 · El dato que dio valor · 1:45 (10:00)
- Pestaña «¿Hay fuga?»: «Un resultado así me hizo desconfiar. Con la etiqueta barajada el modelo cae a 0,509, una
  moneda; sin centroide queda en 0,983 y con solo 8 rasgos físicos en 0,970. No hay fuga: es física.»
- Pestaña «¿Qué lo delata?»: «Lo que más pesa es la forma del tránsito y el centroide: las huellas de los
  impostores que vimos al principio.»
- Pestaña «¿A quién imita?»: «Y el hallazgo que más valor dio: el modelo coincide 96,9 % con el Robovetter, el
  revisor automático de la NASA. Los 1.977 candidatos ya pasaron el Robovetter. Entonces el cero de la prueba no
  se traslada a la lista real: el modelo prioriza, no confirma.»

## 9 · Demostración · 1:30 (11:30)
- Pestaña «La lista»: «Estos son los 20, en estrellas distintas. Del 1 al 8 no cambian al quitar la metalicidad;
  del 9 al 20 casi empatan. El puesto 9, K06132.01, mide 13 radios terrestres: antes de gastar la noche pediría
  velocidad radial.»
- Pestaña «Tablero en vivo»: subir las noches a 40 y bajar el radio máximo a 10. «El comité puede cambiar el
  presupuesto y las restricciones y ver cuántas noches espera perder.»

## 10 · Trabajo futuro · 0:45 (12:15)
- «El paso siguiente es pasar de priorizar a validar: los mejores de la lista por TRICERATOPS o vespa con la curva
  completa, velocidad radial para medir la masa, entrenar con la curva de luz y no solo con el ajuste, y llevarlo
  a TESS.»

## 11 · La respuesta · 0:45 (13:00)
- «Entonces, ¿se puede? Sí: con estrellas que nunca vio, cero noches perdidas en prueba frente a 18 ordenando por
  tamaño.»
- «Con dos condiciones: el modelo prioriza, no confirma, y confío en el orden, no en perder cero noches.»
- «Gracias. Quedo atento a sus preguntas.» Activar «Mostrar anexos» si preguntan por detalles.
