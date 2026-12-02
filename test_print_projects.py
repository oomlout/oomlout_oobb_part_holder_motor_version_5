"""Regression checks for the motor catalogue's print-project rollout."""
import hashlib
import unittest
from unittest.mock import patch

import numpy as np
import trimesh
import action_make_all
import scad_help
import working_scad
import n20
import servo_shared
import working_3mf


class PrintProjects(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.designs = list(working_3mf.active_designs())

    def test_catalogue_and_printed_piece_counts(self):
        self.assertEqual(len(self.designs), 46)
        for ident, option in self.designs:
            with self.subTest(ident=ident):
                source = working_3mf.ROOT / 'parts' / ident / '3dpr.stl'
                count = len(trimesh.load_mesh(source).split(only_watertight=False))
                plates = working_3mf.design_plates(ident, option)
                self.assertEqual(sum(len(p.pieces) for p in plates), count)
                self.assertEqual(len({p.name for p in plates}), len(plates))
                for plate in plates:
                    self.assertEqual(len(plate.pieces), len(plate.slots()))

    def test_original_servo_uses_separate_black_and_teal_pieces(self):
        option = dict(self.designs)[working_3mf.SERVO_STANDARD]
        plates = working_3mf.design_plates(working_3mf.SERVO_STANDARD, option)
        self.assertEqual(len(plates), 9)
        mapping = {plate.pieces[0][0]: plate.slots()[0] for plate in plates}
        self.assertEqual({k for k, v in mapping.items() if v == 2}, {'Holder', 'Bearing retainer'})
        self.assertEqual(set(mapping.values()), {1, 2})

    def test_navigation_matches_production(self):
        for ident, option in self.designs:
            node = working_3mf.ROOT / 'navigation_oobb'
            for i in range(1, 16):
                if option.get(f'taxonomy_{i}'):
                    node /= option[f'taxonomy_{i}']
            src = working_3mf.ROOT / 'parts' / ident / '3dpr.stl'
            self.assertEqual(hashlib.sha256(src.read_bytes()).digest(), hashlib.sha256((node/'3dpr.stl').read_bytes()).digest(), ident)
            self.assertEqual((node/'oomp_id.txt').read_text().strip(), ident)

    def test_safe_shelf_keeps_every_piece_in_bed(self):
        meshes = []
        for i in range(30):
            mesh = trimesh.creation.box(extents=[42, 40, 3])
            meshes.append((str(i), mesh, 1))
        groups = working_3mf.safe_shelf(meshes)
        self.assertEqual(sum(len(g) for g in groups), len(meshes))
        for group in groups:
            for _, mesh, _ in group:
                self.assertTrue(np.all(mesh.bounds[0, :2] >= [23, 3]))
                self.assertTrue(np.all(mesh.bounds[1, :2] <= 253))
                self.assertAlmostEqual(mesh.bounds[0, 2], 0)
            for i, (_, a, _) in enumerate(group):
                for _, b, _ in group[:i]:
                    self.assertFalse(np.all(a.bounds[1, :2] > b.bounds[0, :2]) and np.all(b.bounds[1, :2] > a.bounds[0, :2]))

    def test_cad_filter_matches_part_id_as_well_as_generator_name(self):
        part = {'id': 'oobb_part_motor_pilot', 'oobb_name': 'holder_motor_assembly', 'kwargs': {}}
        with patch.object(scad_help, 'make_scad_generic') as make:
            scad_help.make_parts(parts=[part], filter='oobb_part_motor_pilot')
        make.assert_called_once_with(part)

    def test_tt_plate_retains_its_original_corner_radius(self):
        with patch.object(working_scad.oobb, 'append_full') as append:
            working_scad.tt_v2_add({}, {}, 'oobb_plate', width=5, height=3, depth=8)
        self.assertEqual(append.call_args.kwargs['r'], 5)
        with patch.object(working_scad.oobb, 'append_full') as append:
            working_scad.tt_v2_add({}, {}, 'oobb_cylinder', radius=8, depth=4)
        self.assertNotIn('r', append.call_args.kwargs)

    def test_other_motor_plates_retain_original_corner_radius(self):
        with patch.object(n20.oobb, 'append_full') as append:
            n20.add({}, {}, 'oobb_plate', width=3, height=3, depth=6)
        self.assertEqual(append.call_args.kwargs['r'], 5)
        with patch.object(servo_shared.oobb, 'append_full') as append:
            servo_shared.add({}, {}, 'oobb_plate', width=5, height=3, depth=6)
        self.assertEqual(append.call_args.kwargs['r'], 5)

    def test_default_build_does_not_start_desktop_automation(self):
        with patch.object(action_make_all.working, 'run') as run:
            action_make_all.main()
        values = run.call_args.kwargs
        self.assertFalse(values['run_action'])
        self.assertFalse(values['run_svg'])
        self.assertTrue(values['run_print_projects'])
        self.assertTrue(values['run_books'])
        self.assertTrue(values['run_navigation'])
        self.assertTrue(values['run_catalogue'])


if __name__ == '__main__': unittest.main()
