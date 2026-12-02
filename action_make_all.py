"""Build the motor catalogue and editable print projects without desktop automation."""
import argparse
import working


def main(**kwargs):
    kwargs.setdefault("run_oomp_populate", True)
    kwargs.setdefault("run_oomp", True)
    kwargs.setdefault("run_action", False)
    kwargs.setdefault("run_scad", True)
    kwargs.setdefault("run_svg", False)
    kwargs.setdefault("generate_stl", True)
    kwargs.setdefault("run_print_projects", True)
    kwargs.setdefault("run_books", True)
    kwargs.setdefault("run_navigation", True)
    kwargs.setdefault("run_catalogue", True)
    working.run(**kwargs)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--filter', default='')
    parser.add_argument('--slice', dest='slice_profiles', action='store_true')
    main(**vars(parser.parse_args()))
