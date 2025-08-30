/** @odoo-module **/

import { registry } from "@web/core/registry";
import { formView } from "@web/views/form/form_view";

function setTodayDate(props) {
    // Only set if empty
    if (!props.record.data.visit_date) {
        const today = new Date();
        const yyyy = today.getFullYear();
        const mm = String(today.getMonth() + 1).padStart(2, "0");
        const dd = String(today.getDate()).padStart(2, "0");
        const todayStr = `${yyyy}-${mm}-${dd}`;
        props.record.update({ visit_date: todayStr });
    }
}

const VisitDateExtension = {
    setup() {
        this._super(...arguments);
        setTodayDate(this.props);
    },
};

registry.category("views").add("visit_date_form", {
    ...formView,
    Controller: Object.assign({}, formView.Controller, VisitDateExtension),
});
