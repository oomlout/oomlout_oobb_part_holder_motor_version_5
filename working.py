import copy

def main(**kwargs):
    run_oomp_populate = kwargs.get("run_oomp_populate", True)
    #run_oomp_populate = False
    kwargs["run_oomp_populate"] = run_oomp_populate

    run_oomp = kwargs.get("run_oomp", True)
    #run_oomp = False
    kwargs["run_oomp"] = run_oomp

    run_scad = kwargs.get("run_scad", True)
    #run_scad = False
    kwargs["run_scad"] = run_scad

    # Mechanical builds do not need the starter project's Roboclick/Corel jobs.
    run_action = kwargs.get("run_action", False)
    #run_action = False
    kwargs["run_action"] = run_action

    generate_stl = kwargs.get("generate_stl", False)
    #generate_stl = True
    kwargs["generate_stl"] = generate_stl

    run(**kwargs)

def run(**kwargs):


    kwargs_2 = copy.deepcopy(kwargs)
    #pop run and generate variables from kwargs
    pop_values = ["run_oomp_populate", "run_oomp", "run_scad", "run_action", "generate_stl", "run_svg", "run_print_projects", "run_navigation", "run_catalogue", "run_books", "slice_profiles"]
    for key in pop_values:
        kwargs_2.pop(key, None)


    if kwargs.get("run_oomp_populate", False):
        import working_oomp_populate
        working_oomp_populate.main(**kwargs_2)

    if kwargs.get("run_oomp", False):
        import working_oomp
        working_oomp.main(**kwargs_2)

    if kwargs.get("run_scad", False):        
        kwargs2 = copy.deepcopy(kwargs_2)
        if kwargs.get("generate_stl", False):
            kwargs2["typ"] = "all"
        import working_scad
        working_scad.main(**kwargs2)

    #add run_svg
    if kwargs.get("run_svg", False):        
        import working_svg
        working_svg.main(**kwargs_2)


    if kwargs.get("run_print_projects", False):
        import working_3mf
        working_3mf.main(filter_text=kwargs.get("filter", ""),
                         slice_profiles=kwargs.get("slice_profiles", False))

    if kwargs.get("run_books", False):
        import working_tt_book
        selected = kwargs.get("filter", "")
        if not selected or selected in working_tt_book.IDENT:
            working_tt_book.main()
        import working_n20_book
        if not selected or selected in working_n20_book.IDENT:
            working_n20_book.main()
        import working_n20_bearing_book
        if not selected or selected in working_n20_bearing_book.IDENT:
            working_n20_bearing_book.main()
        import working_servo_standard_book
        if not selected or selected in working_servo_standard_book.IDENT:
            working_servo_standard_book.main()
        import working_servo_micro_book
        if not selected or selected in working_servo_micro_book.IDENT:
            working_servo_micro_book.main()
        import working_nema17_6705_books
        import working_3mf
        matches = [(ident, option) for ident, option in working_3mf.active_designs()
                   if option['motor_type'] == 'stepper' and option.get('bearing_size') == '6705'
                   and option.get('output_style') == 'circle' and selected in ident]
        if matches:
            working_nema17_6705_books.main(filter_text=selected)
        square = [(ident, option) for ident, option in working_3mf.active_designs()
                  if option['motor_type'] == 'stepper' and option.get('bearing_size') == '6705'
                  and option.get('output_style') == 'square_3x3' and selected in ident]
        if square:
            import working_nema17_square_books
            working_nema17_square_books.main(filter_text=selected)
        large = [(ident, option) for ident, option in working_3mf.active_designs()
                 if option['motor_type'] == 'stepper' and option.get('bearing_size') == '6810' and selected in ident]
        if large:
            import working_nema17_6810_book
            working_nema17_6810_book.main(filter_text=selected)

    if kwargs.get("run_navigation", False):
        import working_navigation
        working_navigation.main()

    if kwargs.get("run_catalogue", False):
        import working_catalogue
        working_catalogue.main()

    if kwargs.get("run_action", False):
        import working_action
        working_action.main(**kwargs)    




if __name__ == '__main__':
    kwargs = {}
    main(**kwargs)
