INSERT INTO roles 
(nombre, descripcion)
VALUES
('Administrador', 'Rol de administrador que tendrá todos los permisos del sistema'),
('Empleado', 'Rol de empleado que tendrá permisos limitados del sistema');

INSERT INTO puestos
(puesto)
VALUES
('Jefe de infórmatica'),
('Secretaria'),
('Contador');

INSERT INTO empleados
(nombre, apellido, telefono, fecha_nacimiento, puesto_id)
VALUES
('Miguel', 'Santizo', '5555-5555', '1989-05-10', 1),
('Jocelyn', 'Concúa', '4444-4444', '1994-03-21', 2),
('Diego', 'Cuque', '3333-3333', '1996-06-15', 3);


INSERT INTO usuarios
(usuario, email, password, estado, rol_id, empleado_id)
VALUES
('msantizo', 'msantizo@pruebaintecap.com', 'passMSantizo', 1, 1, 1),
('jconcua', 'jconcua@pruebaintecap.com', 'passJConcua', 1, 2, 2),
('dcuque', 'dcuque@pruebaintecap.com', 'passDCuque', 1, 2, 3);

SELECT	CONCAT(e.nombre, ' ', e.apellido) nombre_completo_empleado,
		p.puesto,
		u.email, 
		r.nombre nombre_rol,
		u.estado activo
FROM	usuarios u,
		empleados e,
		puestos p,
		roles r
WHERE	u.empleado_id = e.empleado_id
AND		e.puesto_id = p.puesto_id
AND		u.rol_id = r.rol_id
ORDER	BY nombre_completo_empleado, puesto, nombre_rol;


CREATE OR REPLACE VIEW vw_usuarios AS
SELECT	CONCAT(e.nombre, ' ', e.apellido) nombre_completo_empleado,
		p.puesto,
		u.email, 
		r.nombre nombre_rol,
		u.estado activo
FROM	usuarios u,
		empleados e,
		puestos p,
		roles r
WHERE	u.empleado_id = e.empleado_id
AND		e.puesto_id = p.puesto_id
AND		u.rol_id = r.rol_id
ORDER	BY nombre_completo_empleado, puesto, nombre_rol;


UPDATE 	empleados
SET		telefono = '2233-4455',
		fecha_nacimiento = '2000-01-01'
WHERE	empleado_id = 3;

SET @empleadoid = (SELECT empleado_id FROM empleados WHERE empleado_id = 3 AND fecha_nacimiento = '2000-01-01');
DELETE FROM usuarios WHERE empleado_id = @empleadoid;
DELETE FROM empleados WHERE empleado_id = @empleadoid;

