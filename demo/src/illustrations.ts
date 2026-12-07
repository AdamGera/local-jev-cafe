import cafe from "../../static/illustrations/cafe.png";
import latte from "../../static/illustrations/latte-hot.png";
import iced from "../../static/illustrations/latte-iced.png";
import cappuccino from "../../static/illustrations/cappuccino-hot.png";
import americano from "../../static/illustrations/americano-hot.png";
import espresso from "../../static/illustrations/espresso-hot.png";
import flatWhite from "../../static/illustrations/flat-white-hot.png";
import mocha from "../../static/illustrations/mocha-hot.png";
import whole from "../../static/illustrations/milk-whole.png";
import skim from "../../static/illustrations/milk-skim.png";
import lactoseFree from "../../static/illustrations/milk-lactose-free.png";
import oat from "../../static/illustrations/milk-oat.png";
import soy from "../../static/illustrations/milk-soy.png";
import almond from "../../static/illustrations/milk-almond.png";
import coconut from "../../static/illustrations/milk-coconut.png";

export const art = {
  cafe, latte, iced, cappuccino, americano, espresso, flatWhite, mocha,
  whole, skim, lactoseFree, oat, soy, almond, coconut,
};
export type Portrait = keyof typeof art;
