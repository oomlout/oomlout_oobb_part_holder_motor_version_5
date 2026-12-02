$fn = 50;

difference() {
	union() {
		translate(v = [0, 0, 0]) {
			rotate(a = [0, 0, 0]) {
				difference() {
					union() {
						translate(v = [0, 0, 0]) {
							rotate(a = [0, 0, 0]) {
								difference() {
									union() {
										hull() {
											translate(v = [-32.0, 32.0, 0]) {
												cylinder(h = 9, r = 5);
											}
											translate(v = [32.0, 32.0, 0]) {
												cylinder(h = 9, r = 5);
											}
											translate(v = [-32.0, -32.0, 0]) {
												cylinder(h = 9, r = 5);
											}
											translate(v = [32.0, -32.0, 0]) {
												cylinder(h = 9, r = 5);
											}
										}
									}
									union() {
										translate(v = [-15.5, -15.5, 9]) {
											rotate(a = [0, 0, 0]) {
												difference() {
													union() {
														translate(v = [0, 0, -12.0]) {
															cylinder(h = 12, r = 1.5);
														}
														translate(v = [0, 0, -1.9]) {
															cylinder(h = 1.9, r1 = 1.8, r2 = 3.6);
														}
														cylinder(h = 250, r = 3.6);
														translate(v = [0, 0, -12.0]) {
															cylinder(h = 12, r = 1.8);
														}
														translate(v = [0, 0, -12.0]) {
															cylinder(h = 12, r = 1.5);
														}
													}
													union();
												}
											}
										}
										translate(v = [-15.5, 15.5, 9]) {
											rotate(a = [0, 0, 0]) {
												difference() {
													union() {
														translate(v = [0, 0, -12.0]) {
															cylinder(h = 12, r = 1.5);
														}
														translate(v = [0, 0, -1.9]) {
															cylinder(h = 1.9, r1 = 1.8, r2 = 3.6);
														}
														cylinder(h = 250, r = 3.6);
														translate(v = [0, 0, -12.0]) {
															cylinder(h = 12, r = 1.8);
														}
														translate(v = [0, 0, -12.0]) {
															cylinder(h = 12, r = 1.5);
														}
													}
													union();
												}
											}
										}
										translate(v = [15.5, -15.5, 9]) {
											rotate(a = [0, 0, 0]) {
												difference() {
													union() {
														translate(v = [0, 0, -12.0]) {
															cylinder(h = 12, r = 1.5);
														}
														translate(v = [0, 0, -1.9]) {
															cylinder(h = 1.9, r1 = 1.8, r2 = 3.6);
														}
														cylinder(h = 250, r = 3.6);
														translate(v = [0, 0, -12.0]) {
															cylinder(h = 12, r = 1.8);
														}
														translate(v = [0, 0, -12.0]) {
															cylinder(h = 12, r = 1.5);
														}
													}
													union();
												}
											}
										}
										translate(v = [15.5, 15.5, 9]) {
											rotate(a = [0, 0, 0]) {
												difference() {
													union() {
														translate(v = [0, 0, -12.0]) {
															cylinder(h = 12, r = 1.5);
														}
														translate(v = [0, 0, -1.9]) {
															cylinder(h = 1.9, r1 = 1.8, r2 = 3.6);
														}
														cylinder(h = 250, r = 3.6);
														translate(v = [0, 0, -12.0]) {
															cylinder(h = 12, r = 1.8);
														}
														translate(v = [0, 0, -12.0]) {
															cylinder(h = 12, r = 1.5);
														}
													}
													union();
												}
											}
										}
										translate(v = [-15.0, 0.0, 3.875]) {
											rotate(a = [0, 0, 150.0]) {
												difference() {
													union() {
														translate(v = [-2.875, -5.0, -4.225]) {
															cube(size = [5.75, 10, 0.3]);
														}
														translate(v = [-2.875, -2.875, -4.5249999999999995]) {
															cube(size = [5.75, 5.75, 0.3]);
														}
														translate(v = [-2.875, -5.0, 3.925]) {
															cube(size = [5.75, 10, 0.3]);
														}
														translate(v = [-2.875, -2.875, 4.225]) {
															cube(size = [5.75, 5.75, 0.3]);
														}
														translate(v = [0, 0, -3.925]) {
															linear_extrude(height = 7.85) {
																polygon(points = [[5.914249999999999, 0.0], [2.957125, 5.1218907443321156], [-2.9571249999999982, 5.1218907443321156], [-5.914249999999999, 7.242867331857232e-16], [-2.9571250000000022, -5.121890744332115], [2.9571249999999956, -5.121890744332118]]);
															}
														}
														translate(v = [-2.875, -5.0, -4.225]) {
															cube(size = [5.75, 10, 0.3]);
														}
														translate(v = [-2.875, -2.875, -4.5249999999999995]) {
															cube(size = [5.75, 5.75, 0.3]);
														}
														translate(v = [-2.875, -5.0, 3.925]) {
															cube(size = [5.75, 10, 0.3]);
														}
														translate(v = [-2.875, -2.875, 4.225]) {
															cube(size = [5.75, 5.75, 0.3]);
														}
														translate(v = [-2.875, -5.0, -4.225]) {
															cube(size = [5.75, 10, 0.3]);
														}
														translate(v = [-2.875, -2.875, -4.5249999999999995]) {
															cube(size = [5.75, 5.75, 0.3]);
														}
														translate(v = [-2.875, -5.0, 3.925]) {
															cube(size = [5.75, 10, 0.3]);
														}
														translate(v = [-2.875, -2.875, 4.225]) {
															cube(size = [5.75, 5.75, 0.3]);
														}
													}
													union();
												}
											}
										}
										translate(v = [0.0, -15.0, 3.875]) {
											rotate(a = [0, 0, -120.0]) {
												difference() {
													union() {
														translate(v = [-2.875, -5.0, -4.225]) {
															cube(size = [5.75, 10, 0.3]);
														}
														translate(v = [-2.875, -2.875, -4.5249999999999995]) {
															cube(size = [5.75, 5.75, 0.3]);
														}
														translate(v = [-2.875, -5.0, 3.925]) {
															cube(size = [5.75, 10, 0.3]);
														}
														translate(v = [-2.875, -2.875, 4.225]) {
															cube(size = [5.75, 5.75, 0.3]);
														}
														translate(v = [0, 0, -3.925]) {
															linear_extrude(height = 7.85) {
																polygon(points = [[5.914249999999999, 0.0], [2.957125, 5.1218907443321156], [-2.9571249999999982, 5.1218907443321156], [-5.914249999999999, 7.242867331857232e-16], [-2.9571250000000022, -5.121890744332115], [2.9571249999999956, -5.121890744332118]]);
															}
														}
														translate(v = [-2.875, -5.0, -4.225]) {
															cube(size = [5.75, 10, 0.3]);
														}
														translate(v = [-2.875, -2.875, -4.5249999999999995]) {
															cube(size = [5.75, 5.75, 0.3]);
														}
														translate(v = [-2.875, -5.0, 3.925]) {
															cube(size = [5.75, 10, 0.3]);
														}
														translate(v = [-2.875, -2.875, 4.225]) {
															cube(size = [5.75, 5.75, 0.3]);
														}
														translate(v = [-2.875, -5.0, -4.225]) {
															cube(size = [5.75, 10, 0.3]);
														}
														translate(v = [-2.875, -2.875, -4.5249999999999995]) {
															cube(size = [5.75, 5.75, 0.3]);
														}
														translate(v = [-2.875, -5.0, 3.925]) {
															cube(size = [5.75, 10, 0.3]);
														}
														translate(v = [-2.875, -2.875, 4.225]) {
															cube(size = [5.75, 5.75, 0.3]);
														}
													}
													union();
												}
											}
										}
										translate(v = [0.0, 15.0, 3.875]) {
											rotate(a = [0, 0, 60.0]) {
												difference() {
													union() {
														translate(v = [-2.875, -5.0, -4.225]) {
															cube(size = [5.75, 10, 0.3]);
														}
														translate(v = [-2.875, -2.875, -4.5249999999999995]) {
															cube(size = [5.75, 5.75, 0.3]);
														}
														translate(v = [-2.875, -5.0, 3.925]) {
															cube(size = [5.75, 10, 0.3]);
														}
														translate(v = [-2.875, -2.875, 4.225]) {
															cube(size = [5.75, 5.75, 0.3]);
														}
														translate(v = [0, 0, -3.925]) {
															linear_extrude(height = 7.85) {
																polygon(points = [[5.914249999999999, 0.0], [2.957125, 5.1218907443321156], [-2.9571249999999982, 5.1218907443321156], [-5.914249999999999, 7.242867331857232e-16], [-2.9571250000000022, -5.121890744332115], [2.9571249999999956, -5.121890744332118]]);
															}
														}
														translate(v = [-2.875, -5.0, -4.225]) {
															cube(size = [5.75, 10, 0.3]);
														}
														translate(v = [-2.875, -2.875, -4.5249999999999995]) {
															cube(size = [5.75, 5.75, 0.3]);
														}
														translate(v = [-2.875, -5.0, 3.925]) {
															cube(size = [5.75, 10, 0.3]);
														}
														translate(v = [-2.875, -2.875, 4.225]) {
															cube(size = [5.75, 5.75, 0.3]);
														}
														translate(v = [-2.875, -5.0, -4.225]) {
															cube(size = [5.75, 10, 0.3]);
														}
														translate(v = [-2.875, -2.875, -4.5249999999999995]) {
															cube(size = [5.75, 5.75, 0.3]);
														}
														translate(v = [-2.875, -5.0, 3.925]) {
															cube(size = [5.75, 10, 0.3]);
														}
														translate(v = [-2.875, -2.875, 4.225]) {
															cube(size = [5.75, 5.75, 0.3]);
														}
													}
													union();
												}
											}
										}
										translate(v = [15.0, 0.0, 3.875]) {
											rotate(a = [0, 0, -30.0]) {
												difference() {
													union() {
														translate(v = [-2.875, -5.0, -4.225]) {
															cube(size = [5.75, 10, 0.3]);
														}
														translate(v = [-2.875, -2.875, -4.5249999999999995]) {
															cube(size = [5.75, 5.75, 0.3]);
														}
														translate(v = [-2.875, -5.0, 3.925]) {
															cube(size = [5.75, 10, 0.3]);
														}
														translate(v = [-2.875, -2.875, 4.225]) {
															cube(size = [5.75, 5.75, 0.3]);
														}
														translate(v = [0, 0, -3.925]) {
															linear_extrude(height = 7.85) {
																polygon(points = [[5.914249999999999, 0.0], [2.957125, 5.1218907443321156], [-2.9571249999999982, 5.1218907443321156], [-5.914249999999999, 7.242867331857232e-16], [-2.9571250000000022, -5.121890744332115], [2.9571249999999956, -5.121890744332118]]);
															}
														}
														translate(v = [-2.875, -5.0, -4.225]) {
															cube(size = [5.75, 10, 0.3]);
														}
														translate(v = [-2.875, -2.875, -4.5249999999999995]) {
															cube(size = [5.75, 5.75, 0.3]);
														}
														translate(v = [-2.875, -5.0, 3.925]) {
															cube(size = [5.75, 10, 0.3]);
														}
														translate(v = [-2.875, -2.875, 4.225]) {
															cube(size = [5.75, 5.75, 0.3]);
														}
														translate(v = [-2.875, -5.0, -4.225]) {
															cube(size = [5.75, 10, 0.3]);
														}
														translate(v = [-2.875, -2.875, -4.5249999999999995]) {
															cube(size = [5.75, 5.75, 0.3]);
														}
														translate(v = [-2.875, -5.0, 3.925]) {
															cube(size = [5.75, 10, 0.3]);
														}
														translate(v = [-2.875, -2.875, 4.225]) {
															cube(size = [5.75, 5.75, 0.3]);
														}
													}
													union();
												}
											}
										}
										translate(v = [0, 0, -1]) {
											cylinder(h = 11, r = 11.2);
										}
										translate(v = [-30.0, -30.0, -1]) {
											cylinder(h = 11, r = 3.25);
										}
										translate(v = [-30.0, -22.5, -1]) {
											cylinder(h = 11, r = 1.8);
										}
										translate(v = [-30.0, -15.0, -1]) {
											cylinder(h = 11, r = 3.25);
										}
										translate(v = [-30.0, -7.5, -1]) {
											cylinder(h = 11, r = 1.8);
										}
										translate(v = [-30.0, 0.0, -1]) {
											cylinder(h = 11, r = 3.25);
										}
										translate(v = [-30.0, 7.5, -1]) {
											cylinder(h = 11, r = 1.8);
										}
										translate(v = [-30.0, 15.0, -1]) {
											cylinder(h = 11, r = 3.25);
										}
										translate(v = [-30.0, 22.5, -1]) {
											cylinder(h = 11, r = 1.8);
										}
										translate(v = [-30.0, 30.0, -1]) {
											cylinder(h = 11, r = 3.25);
										}
										translate(v = [-22.5, -30.0, -1]) {
											cylinder(h = 11, r = 1.8);
										}
										translate(v = [-22.5, -22.5, -1]) {
											cylinder(h = 11, r = 1.8);
										}
										translate(v = [-22.5, -15.0, -1]) {
											cylinder(h = 11, r = 1.8);
										}
										translate(v = [-22.5, -7.5, -1]) {
											cylinder(h = 11, r = 1.8);
										}
										translate(v = [-22.5, 0.0, -1]) {
											cylinder(h = 11, r = 1.8);
										}
										translate(v = [-22.5, 7.5, -1]) {
											cylinder(h = 11, r = 1.8);
										}
										translate(v = [-22.5, 15.0, -1]) {
											cylinder(h = 11, r = 1.8);
										}
										translate(v = [-22.5, 22.5, -1]) {
											cylinder(h = 11, r = 1.8);
										}
										translate(v = [-22.5, 30.0, -1]) {
											cylinder(h = 11, r = 1.8);
										}
										translate(v = [-15.0, -30.0, -1]) {
											cylinder(h = 11, r = 3.25);
										}
										translate(v = [-15.0, -22.5, -1]) {
											cylinder(h = 11, r = 1.8);
										}
										translate(v = [-15.0, -7.5, -1]) {
											cylinder(h = 11, r = 1.8);
										}
										translate(v = [-15.0, 0.0, -1]) {
											cylinder(h = 11, r = 3.25);
										}
										translate(v = [-15.0, 7.5, -1]) {
											cylinder(h = 11, r = 1.8);
										}
										translate(v = [-15.0, 22.5, -1]) {
											cylinder(h = 11, r = 1.8);
										}
										translate(v = [-15.0, 30.0, -1]) {
											cylinder(h = 11, r = 3.25);
										}
										translate(v = [-7.5, -30.0, -1]) {
											cylinder(h = 11, r = 1.8);
										}
										translate(v = [-7.5, -22.5, -1]) {
											cylinder(h = 11, r = 1.8);
										}
										translate(v = [-7.5, -15.0, -1]) {
											cylinder(h = 11, r = 1.8);
										}
										translate(v = [-7.5, 15.0, -1]) {
											cylinder(h = 11, r = 1.8);
										}
										translate(v = [-7.5, 22.5, -1]) {
											cylinder(h = 11, r = 1.8);
										}
										translate(v = [-7.5, 30.0, -1]) {
											cylinder(h = 11, r = 1.8);
										}
										translate(v = [0.0, -30.0, -1]) {
											cylinder(h = 11, r = 3.25);
										}
										translate(v = [0.0, -22.5, -1]) {
											cylinder(h = 11, r = 1.8);
										}
										translate(v = [0.0, -15.0, -1]) {
											cylinder(h = 11, r = 3.25);
										}
										translate(v = [0.0, 15.0, -1]) {
											cylinder(h = 11, r = 3.25);
										}
										translate(v = [0.0, 22.5, -1]) {
											cylinder(h = 11, r = 1.8);
										}
										translate(v = [0.0, 30.0, -1]) {
											cylinder(h = 11, r = 3.25);
										}
										translate(v = [7.5, -30.0, -1]) {
											cylinder(h = 11, r = 1.8);
										}
										translate(v = [7.5, -22.5, -1]) {
											cylinder(h = 11, r = 1.8);
										}
										translate(v = [7.5, -15.0, -1]) {
											cylinder(h = 11, r = 1.8);
										}
										translate(v = [7.5, 15.0, -1]) {
											cylinder(h = 11, r = 1.8);
										}
										translate(v = [7.5, 22.5, -1]) {
											cylinder(h = 11, r = 1.8);
										}
										translate(v = [7.5, 30.0, -1]) {
											cylinder(h = 11, r = 1.8);
										}
										translate(v = [15.0, -30.0, -1]) {
											cylinder(h = 11, r = 3.25);
										}
										translate(v = [15.0, -22.5, -1]) {
											cylinder(h = 11, r = 1.8);
										}
										translate(v = [15.0, -7.5, -1]) {
											cylinder(h = 11, r = 1.8);
										}
										translate(v = [15.0, 0.0, -1]) {
											cylinder(h = 11, r = 3.25);
										}
										translate(v = [15.0, 7.5, -1]) {
											cylinder(h = 11, r = 1.8);
										}
										translate(v = [15.0, 22.5, -1]) {
											cylinder(h = 11, r = 1.8);
										}
										translate(v = [15.0, 30.0, -1]) {
											cylinder(h = 11, r = 3.25);
										}
										translate(v = [22.5, -30.0, -1]) {
											cylinder(h = 11, r = 1.8);
										}
										translate(v = [22.5, -22.5, -1]) {
											cylinder(h = 11, r = 1.8);
										}
										translate(v = [22.5, -15.0, -1]) {
											cylinder(h = 11, r = 1.8);
										}
										translate(v = [22.5, -7.5, -1]) {
											cylinder(h = 11, r = 1.8);
										}
										translate(v = [22.5, 0.0, -1]) {
											cylinder(h = 11, r = 1.8);
										}
										translate(v = [22.5, 7.5, -1]) {
											cylinder(h = 11, r = 1.8);
										}
										translate(v = [22.5, 15.0, -1]) {
											cylinder(h = 11, r = 1.8);
										}
										translate(v = [22.5, 22.5, -1]) {
											cylinder(h = 11, r = 1.8);
										}
										translate(v = [22.5, 30.0, -1]) {
											cylinder(h = 11, r = 1.8);
										}
										translate(v = [30.0, -30.0, -1]) {
											cylinder(h = 11, r = 3.25);
										}
										translate(v = [30.0, -22.5, -1]) {
											cylinder(h = 11, r = 1.8);
										}
										translate(v = [30.0, -15.0, -1]) {
											cylinder(h = 11, r = 3.25);
										}
										translate(v = [30.0, -7.5, -1]) {
											cylinder(h = 11, r = 1.8);
										}
										translate(v = [30.0, 0.0, -1]) {
											cylinder(h = 11, r = 3.25);
										}
										translate(v = [30.0, 7.5, -1]) {
											cylinder(h = 11, r = 1.8);
										}
										translate(v = [30.0, 15.0, -1]) {
											cylinder(h = 11, r = 3.25);
										}
										translate(v = [30.0, 22.5, -1]) {
											cylinder(h = 11, r = 1.8);
										}
										translate(v = [30.0, 30.0, -1]) {
											cylinder(h = 11, r = 3.25);
										}
									}
								}
							}
						}
						translate(v = [0, 0, -15]) {
							rotate(a = [0, 0, 0]) {
								difference() {
									union() {
										translate(v = [-21.15, -21.15, -38]) {
											cube(size = [42.3, 42.3, 38]);
										}
										cylinder(h = 2, r = 11.0);
										cylinder(h = 24, r = 2.5);
									}
									union() {
										translate(v = [-15.5, -15.5, -4.5]) {
											cylinder(h = 5, r = 1.5);
										}
										translate(v = [-15.5, 15.5, -4.5]) {
											cylinder(h = 5, r = 1.5);
										}
										translate(v = [15.5, -15.5, -4.5]) {
											cylinder(h = 5, r = 1.5);
										}
										translate(v = [15.5, 15.5, -4.5]) {
											cylinder(h = 5, r = 1.5);
										}
									}
								}
							}
						}
					}
					union();
				}
			}
		}
	}
	union();
}
